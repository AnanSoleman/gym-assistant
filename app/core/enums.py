from enum import StrEnum


class LogLevel(StrEnum):
    """How much the app writes to its log."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Role(StrEnum):
    """Who is speaking in a conversation with the model."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ClassType(StrEnum):
    """The kinds of group class the gym runs."""
    YOGA = "yoga"
    PILATES = "pilates"
    ZUMBA = "zumba"
    CROSSFIT = "crossfit"
    HIIT = "hiit"


class Weekday(StrEnum):
    """Days of the week, starting from Saturday like the gym's week."""
    SATURDAY = "saturday"
    SUNDAY = "sunday"
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"

    
class DocumentType(StrEnum):
    """The only kinds of file the gym may upload (an allowlist)."""
    PDF = "pdf"
    TXT = "txt"
    MD = "md"