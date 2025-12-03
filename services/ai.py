import asyncio

from fastapi import HTTPException, status
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser

from config import settings

from schemas.file import FileContentSchema
from schemas.constraints import ConstraintsSchema
from schemas.ai import (
    ScoreSchema,
    EstimateAISchema,
    TopPickSchemas,
    TopPickSchema,
    TopPickSchemaWithFullContent,
    TopPickSchemaWithGeneratedPlan,
    TopPickSchemaWithExperimentalCard,
)
from static.prompts import (
    PULL_IDEA_PROMPT,
    SCORE_PROMPT,
    ESTIMATE_PROMPT,
    TOP_PICK_PROMPT,
    PLAN_GENERATION_PROMPT,
    EXPERIMENT_CARD_PROMPT,
)

from enums.ai import AIStep


class AIService:
    def __init__(self):
        self._llm = ChatOpenAI(
            model=settings.ai.MODEL,
            api_key=settings.ai.API_KEY,
        )

    async def run(self, data: list[FileContentSchema], constraints: ConstraintsSchema):
        try:
            updated_data = await self.map_all(data, constraints)
            top_picks = await self.run_agent(
                AIStep.TOP_PICK, **{"constraints": constraints, "ideas": updated_data}
            )

            top_picks_extended = self.__merge_content(data, top_picks.data)

            with_plans = await self.map_top_picks(top_picks_extended, constraints)
            return with_plans
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=e
            )

    def __merge_content(
        self, data: list[FileContentSchema], top_picks: list[TopPickSchema]
    ):
        result = []
        for pick in top_picks:
            d = pick.model_dump()
            d["full_content"] = data[d["idx"]].content
            result.append(TopPickSchemaWithFullContent.model_construct(**d))
        return result

    async def map_all(
        self, data: list[FileContentSchema], constraints: ConstraintsSchema
    ):
        tasks = []
        for file_content in data:
            tasks.append(self.pull_poc_risks(constraints, file_content))

        return await asyncio.gather(*tasks)

    async def pull_poc_risks(
        self, constraints: ConstraintsSchema, file_content: FileContentSchema
    ):
        idea = await self.run_agent(
            AIStep.GET_IDEA, **{"content": file_content.content}
        )
        score = await self.run_agent(
            AIStep.SCORE, **{"constraints": constraints, "idea": idea}
        )
        estimate = await self.run_agent(
            AIStep.ESTIMATE,
            **{"scores": score, "idea": idea, "constraints": constraints},
        )
        return {
            "idea": idea,
            "idx": file_content.idx,
            "score": score.model_dump(),
            "estimate": estimate.model_dump(),
        }

    async def map_top_picks(
        self, data: list[TopPickSchemaWithFullContent], constraints: ConstraintsSchema
    ):
        updated = []
        for poc in data:
            updated.append(self.update_top_pick(poc, constraints))

        return await asyncio.gather(*updated)

    async def update_top_pick(
        self, data: TopPickSchemaWithFullContent, constraints: dict
    ):
        kwargs = data.model_dump() | {"constraints": constraints}
        with_planned = await self.run_agent(AIStep.GENERATE_PLAN, **kwargs)
        kwargs = kwargs | with_planned.model_dump()
        with_experiment_card = await self.run_agent(AIStep.EXPERIMENT_CARD, **kwargs)
        return with_experiment_card

    async def run_agent(self, step: AIStep, **kwargs):
        prompt = None
        parser = None
        pydantic_model = None
        data = kwargs
        match step:
            case AIStep.GET_IDEA:
                prompt = PULL_IDEA_PROMPT
            case AIStep.SCORE:
                prompt = SCORE_PROMPT
                pydantic_model = ScoreSchema
            case AIStep.ESTIMATE:
                prompt = ESTIMATE_PROMPT
                pydantic_model = EstimateAISchema
            case AIStep.TOP_PICK:
                prompt = TOP_PICK_PROMPT
                pydantic_model = TopPickSchemas
            case AIStep.GENERATE_PLAN:
                prompt = PLAN_GENERATION_PROMPT
                pydantic_model = TopPickSchemaWithGeneratedPlan
            case AIStep.EXPERIMENT_CARD:
                prompt = EXPERIMENT_CARD_PROMPT
                pydantic_model = TopPickSchemaWithExperimentalCard

        if pydantic_model:
            parser = PydanticOutputParser(pydantic_object=pydantic_model)
            data = data | {"format_instructions": parser.get_format_instructions()}
            agent = prompt | self._llm | parser
        else:
            agent = prompt | self._llm

        return await agent.ainvoke(data)
