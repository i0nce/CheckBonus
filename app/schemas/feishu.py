from pydantic import BaseModel, ConfigDict, Field


class FeishuEventIn(BaseModel):
    schema_version: str | None = Field(default=None, alias="schema")
    type: str | None = None
    token: str | None = None
    challenge: str | None = None
    header: dict | None = None
    event: dict | None = None

    model_config = ConfigDict(populate_by_name=True)
