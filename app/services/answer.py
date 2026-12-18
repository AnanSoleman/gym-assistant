import logging

from app.core.config import Settings
from app.core.enums import Role
from app.prompts.system import GYM_ASSISTANT
from app.providers.llm.openai_compatible import OpenAICompatibleLLM

logger = logging.getLogger(__name__)


class AnswerService:
    """Answers a member's question from the gym's information."""

    def __init__(self, llm: OpenAICompatibleLLM, settings: Settings):
        self.llm = llm
        self.settings = settings
        # Read the gym's information once, not on every question
        self.gym_info = settings.GYM_INFO_PATH.read_text(encoding="utf-8")

    def answer(self, question: str) -> str:
        messages = [
            {
                "role": Role.SYSTEM,
                "content": GYM_ASSISTANT.format(
                    gym_name=self.settings.GYM_NAME,
                    gym_info=self.gym_info,
                ),
            },
            {"role": Role.USER, "content": question},
        ]
        reply = self.llm.chat(messages)

        if reply.tokens_in > self.settings.PROMPT_TOKENS_WARNING:
            logger.warning("Expensive question: %d tokens in", reply.tokens_in)
        return reply.text