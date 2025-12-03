from enum import StrEnum


class AIStep(StrEnum):
    GET_IDEA = "get_idea"
    SCORE = "score"
    ESTIMATE = "estimate"
    TOP_PICK = "top_pick"
    GENERATE_PLAN = "generate_plan"
    EXPERIMENT_CARD = "experiment_card"
