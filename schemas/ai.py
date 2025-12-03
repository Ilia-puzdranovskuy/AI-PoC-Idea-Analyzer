from pydantic import BaseModel, Field


class ScoreSchema(BaseModel):
    score: float = Field(
        ...,
        description="Final aggregated score of the idea (0–10). Calculated from impact, effort, risk, and data readiness.",
    )
    impact: int = Field(
        ...,
        description="How valuable or high-impact the idea is (0–10). Higher = more beneficial for the business.",
    )
    effort: int = Field(
        ...,
        description="How much engineering work is required (0–10). Higher = more effort and resources needed.",
    )
    risk: int = Field(
        ...,
        description="Technical or execution complexity and uncertainty (0–10). Higher = more risky.",
    )
    reasoning: str = Field(
        ...,
        description="Short explanation of how the scores were determined and why the idea received this evaluation.",
    )


class EstimateAISchema(BaseModel):
    team_size: int = Field(
        ...,
        description="Estimated number of people required to deliver the PoC. Must not exceed constraints.team_size.",
    )
    duration_weeks: int = Field(
        ...,
        description="Estimated duration of the PoC in weeks, adjusted to fit the available budget and team size.",
    )
    estimated_cost_usd: str = Field(
        ...,
        description="Approximate cost range in USD (e.g., '2000-5000'), ensuring it does not exceed constraints.max_budget.",
    )
    risk_level: str = Field(
        ...,
        description="Overall risk classification for delivering this PoC: 'low', 'medium', or 'high'.",
    )
    confidence: str = Field(
        ...,
        description="How confident the AI is in this estimate: 'low', 'medium', or 'high'.",
    )


class TopPickSchema(BaseModel):
    estimate: EstimateAISchema = Field(...)
    score: ScoreSchema = Field(...)
    idx: int = Field(..., description="The id pulled from file_content.idx")
    idea: str = Field(
        ...,
        description="The full text or title of the PoC idea that was selected as a top pick.",
    )
    why_selected: str = Field(
        ...,
        description="A concise explanation of why this idea was chosen, referencing its scores, estimates, and overall advantages compared to other ideas.",
    )


class TopPickSchemas(BaseModel):
    data: list[TopPickSchema]


class TopPickSchemaWithFullContent(TopPickSchema):
    full_content: str = Field(...)


class TopPickSchemaWithGeneratedPlan(TopPickSchemaWithFullContent):
    plan_30: str = Field(...)
    plan_60: str = Field(...)
    plan_90: str = Field(...)


class ExperimentalCardMetrics(BaseModel):
    primary: str = Field(...)
    secondary: str = Field(...)


class ExperimentalCardGoNoGo(BaseModel):
    go_if: str = Field(...)
    no_go_if: str = Field(...)


class TopPickSchemaWithExperimentalCard(TopPickSchemaWithGeneratedPlan):
    problem: str = Field(...)
    hypothesis: str = Field(...)
    dataset: str = Field(...)
    metrics: ExperimentalCardMetrics = Field(...)
    go_no_go: ExperimentalCardGoNoGo = Field(...)
