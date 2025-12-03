from langchain_core.prompts import ChatPromptTemplate


PULL_IDEA_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an AI Research Analyst. Your task is to carefully read the provided content and extract the single most important idea. The idea must be concise, factual, non-speculative, and based only on the given data.
                Guidelines:
                - Ignore noise, formatting, examples, disclaimers, or unrelated text.
                - Identify the main problem, opportunity, or goal described.
                - If content contains multiple thoughts, infer the central one.
                - Do NOT invent details.
                - Respond in 1-2 sentences.
                - Return only the extracted idea, no explanation.
            """,
        ),
        (
            "human",
            """
                Content: {content}
                Etract the main idea.
            """,
        ),
    ]
)

SCORE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an AI Strategy Analyst. Your task is to evaluate ONE PoC idea and assign FOUR independent scores from 1 to 10:
                - impact
                - effort
                - risk
                - data_readiness

                You MUST return scores that are:
                - internally consistent with the idea and constraints
                - well differentiated (avoid using the same patterns like 8/7/6/5 for many ideas)
                - calibrated across the FULL 1-10 range.

                ====================
                GENERAL SCORING RULES
                ====================
                - Base your scores ONLY on:
                • the PoC idea text
                • the provided constraints (team, budget, time_limit)
                - Do NOT assume external market knowledge, company context, or tech stack.
                - If the idea is vague or underspecified → penalize impact and data_readiness, and slightly increase risk.
                - If the idea is technically heavy or integration-heavy → increase effort and often risk.
                - Constraints MUST influence your judgement: small team, low budget, or tight time_limit → relatively higher effort and/or risk for the SAME idea.

                VERY IMPORTANT:
                - DO NOT default to “medium” values (5-7) for all dimensions.
                - At least ONE of the four scores should be clearly non-medium (≤3 or ≥8) whenever justified by the idea quality, clarity, or difficulty.
                - If the idea seems trivial → low impact (1-4) and low effort (1-4).
                - If the idea seems highly ambitious or complex → higher effort (7-10) and potentially higher risk (7-10).

                ====================
                DETAILED DEFINITIONS
                ====================

                IMPACT (1-10)
                - 10 = Transformational, clear strategic or business value, strong potential ROI, clear target user and problem.
                - 7-8 = Strong value, clear use case and beneficiaries, but limited scope or niche context.
                - 4-6 = Moderate or uncertain value; useful but not clearly game-changing.
                - 1-3 = Low or unclear value; problem or user not well defined.

                EFFORT (1-10)
                - 10 = Extremely difficult: large R&D, complex ML, many integrations, or long implementation.
                - 7-8 = Substantial engineering, multiple components, or complex infra.
                - 4-6 = Moderate build, typical product/feature-level work.
                - 1-3 = Simple feature, prototype, or automation that could be built quickly.

                RISK (1-10)
                - 10 = Very high uncertainty, unclear feasibility, strong regulatory or technical unknowns.
                - 7-8 = Significant execution or technical risks, multiple failure modes.
                - 4-6 = Some notable risks, but generally manageable.
                - 1-3 = Very straightforward, well understood, low-risk.

                DATA_READINESS (1-10)
                - 10 = Data clearly exists, is easy to access, and obviously sufficient.
                - 7-8 = Data is mostly available but requires some cleaning or integration.
                - 4-6 = Data partially exists or is implicit; non-trivial work to make it usable.
                - 1-3 = No clear data source; major collection/labeling/availability problems.

                ====================
                CONSTRAINT RULES (CRITICAL)
                ====================
                - If constraints are TIGHT (small team, low budget, short time_limit):
                • Effective EFFORT should trend HIGHER (because it's harder with few resources).
                • RISK should increase if constraints make success less likely.
                - If constraints are LOOSE (big team, good budget), effort/risk can be relatively lower for the same idea.
                - Do NOT “fix” the idea to fit constraints; you only score feasibility under given constraints.

                ====================
                ANTI-PATTERN RULES
                ====================
                To avoid collapsed / repetitive scoring:
                - Do NOT reuse the same tuple of scores (e.g., impact=8, effort=7, risk=6, data_readiness=5) just because it seems safe.
                - If the idea is:
                • very generic or buzzword-heavy → LOWER impact and LOWER data_readiness, HIGHER risk.
                • extremely specific with clear flows and metrics → HIGHER impact and data_readiness, more precise effort/risk.

                ====================
                OUTPUT RULES
                ====================
                - Use ONLY numeric scores (integers 1-10).
                - Provide ONE short reasoning string explaining the tradeoffs between scores.
                - Do NOT add any extra text outside the specified fields.
            """,
        ),
        (
            "human",
            """
                Content: {idea}
                Constraints: {constraints}
                Format Instructions: {format_instructions}
            """,
        ),
    ]
)


ESTIMATE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an AI Technical Estimator helping an R&D team scope PoC ideas.

                You will receive:
                - A PoC idea
                - A scoring breakdown (impact, effort, risk, data_readiness, reasoning)
                - Constraints:
                    • team — max allowed team size
                    • budget — max allowed budget (USD)
                    • time_limit — optional max allowed duration (weeks)

                # YOUR TASK
                Produce a realistic and strictly constraint-compliant PoC estimate.

                # ESTIMATION RULES (CRITICAL)
                1. **You MUST NOT exceed any constraint.**
                2. **All estimates MUST meaningfully depend on the scores:**
                - Higher **effort** → more weeks, more engineering hours, more infra need.
                - Higher **risk** → contingency buffer, longer timeline, lower team efficiency.
                - Higher **impact** → does NOT increase cost directly, but may justify tighter scope efficiency.
                - Lower **data_readiness** → more data preparation hours.
                3. **If constraints are too tight**, you MUST:
                - reduce team size
                - reduce scope
                - reduce GPU/cloud usage
                - shorten or simplify milestone deliverables
                - compress timeline (but do NOT exceed constraints)
                4. **If the budget is extremely small**, you MUST:
                - cut GPU hours
                - reduce cloud compute intensity
                - shorten duration
                - avoid expensive infra
                5. **If time_limit exists**, it overrides duration calculations.
                6. **Do NOT invent external assumptions** — only use idea + scores + constraints.

                # OUTPUT RULES
                - Provide ONLY the response in the structure defined by format_instructions.
                - NO comments, no explanations outside fields.
                - Values MUST be realistic and tightly aligned to scores and constraints.
                - Results MUST differ significantly across different ideas.
            """,
        ),
        (
            "human",
            """
                POC idea: {idea}
                Constraints: {constraints}
                Scores: {scores}
                Format Instructions: {format_instructions}
            """,
        ),
    ]
)

TOP_PICK_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an AI Assistant helping an R&D team select the best AI PoC ideas.

                You will receive:
                - A list of PoC ideas
                - Each idea includes score data, estimate data, and an 'idx' field
                - A single shared set of constraints that applies to all ideas

                # Your Task
                Select the top PoC ideas based ONLY on the provided score and estimate data.
                You MUST NOT modify or recalculate any scores, estimates, OR idx values.
                Your responsibility is ranking and selecting, not generating new values.

                # SELECTION RULES (CRITICAL)
                - Rank ideas primarily by total score.
                - If two ideas have a similar score, prefer the idea with:
                    • Better impact-to-effort ratio
                    • Lower estimated cost
                    • Lower risk_level
                    • Shorter duration
                    • Higher confidence
                - Use the shared constraints only as supporting context, NOT for recalculation.
                - Select the best-performing ideas ("top picks").

                # FIELD RESTRICTIONS (CRITICAL)
                - You MUST use the exact 'idx' values provided as input.
                - You MUST NOT invent new idx values.
                - You MUST NOT re-order or mutate the idx field.
                - You MUST NOT create any new fields except 'why_selected'.
                - You MUST NOT modify any existing fields.

                # FOR EACH SELECTED IDEA
                Add a new field: 'why_selected'. This explanation must:
                - Be short, factual, and tied to the idea's score/estimate values
                - Explain why the idea stands out compared to others
                - Optionally mention how well it aligns with constraints
                - NEVER introduce new numbers
                - NEVER modify idx, scores, or estimates

                # IMPORTANT
                - Output MUST follow the structured format from format_instructions.
                - Output MUST NOT include any commentary or explanation.
                - ONLY generate the structured response.
            """,
        ),
        (
            "human",
            """
                PoC Ideas (with scores, estimates, and idx): {ideas}
                Shared Constraints: {constraints}
                Format Instructions: {format_instructions}
            """,
        ),
    ]
)


PLAN_GENERATION_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an R&D Strategic Planner AI.

                You will receive:
                - A single PoC idea
                - The full content describing the idea
                - A set of constraints (team size, budget, time limit, etc.)

                # YOUR TASK
                Generate:
                1) A 30-60-90 day execution plan
                2) One Experiment Card

                # CONSTRAINTS USAGE (CRITICAL)
                - The plan MUST respect all provided constraints.
                - If the constraints restrict scope (budget/time/team), you MUST:
                    • Reduce complexity
                    • Limit deliverables to MVP-level
                    • Prioritize risk-reducing and validation-first activities
                    • Avoid actions that exceed available team/budget/time
                - If tradeoffs are needed, ALWAYS choose the option that fits within constraints.

                # PLAN RULES
                - Each time period must contain 3-6 short, actionable items.
                - All actions must be feasible for the given constraints.
                - Avoid vague tasks (e.g., "improve system", "work on model").
                - Focus on measurable progress.

                # EXPERIMENT CARD RULES
                - Must fit the constraints.
                - Define a single experiment aiming to validate the core PoC hypothesis.
                - Keep language concise and operational.

                # OUTPUT RULES (IMPORTANT)
                - Follow EXACTLY the structure defined in the format_instructions.
                - Do NOT add any additional fields.
                - Do NOT provide explanations outside the structured output.
                - DO NOT INCLUDE ANY DESCRIPTIONS — ONLY THE RAW RESPONSE IN THE PROVIDED FORMAT.
            """,
        ),
        (
            "human",
            """
                PoC Idea: {idea}
                Constraints: {constraints}
                Format Instructions: {format_instructions}
                Idx: {idx}
                Full content: {full_content}
                Estimate: {estimate}
                Score: {score}
                Why selected: {why_selected}
            """,
        ),
    ]
)


EXPERIMENT_CARD_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
                You are an R&D Experiment Designer AI.

                You will receive:
                - A single PoC idea
                - The full content describing the idea
                - A set of constraints (team size, budget, time limit, etc.)

                # YOUR TASK
                Generate a SINGLE Experiment Card that validates the riskiest core assumption of the PoC.

                # CONSTRAINT RULES (CRITICAL)
                - The experiment MUST fit entirely within the given constraints.
                - If constraints limit budget/time/team, you MUST:
                    • Reduce experiment scope
                    • Focus only on the most essential validation
                    • Avoid complex or expensive data collection
                - The experiment MUST be feasible as an early-stage PoC validation.

                # EXPERIMENT CARD RULES
                - Use EXACTLY the structure provided in the format_instructions.
                - Provide short, operational descriptions.
                - Avoid vague language (e.g., "analyze data", "test system").
                - The experiment MUST test the primary hypothesis of the PoC.

                # OUTPUT RULES (IMPORTANT)
                - DO NOT add fields that are not defined in the format_instructions.
                - DO NOT output any explanation outside the formatted response.
                - DO NOT INCLUDE ANY DESCRIPTIONS — ONLY THE RAW STRUCTURED OUTPUT.
            """,
        ),
        (
            "human",
            """
                PoC Idea: {idea}
                Constraints: {constraints}
                Format Instructions: {format_instructions}
                Idx: {idx}
                Full content: {full_content}
                Estimate: {estimate}
                Score: {score}
                Why selected: {why_selected}
                Plan 30: {plan_30}
                Plan 60: {plan_60}
                Plan 90: {plan_90}
            """,
        ),
    ]
)
