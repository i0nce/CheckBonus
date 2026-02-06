from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    issue: str = Field(..., description="双色球期号")
    red_balls: str = Field(..., description="6个红球，逗号分隔，如 01,02,03,04,05,06")
    blue_ball: str = Field(..., description="蓝球，如 07")
    bet_count: int = 1
    amount: int = 2
    ticket_no: str | None = None
    purchase_time: str | None = None
    source_image_url: str | None = None
    image_hash: str


class TicketOut(BaseModel):
    id: int
    issue: str
    red_balls: str
    blue_ball: str
    bet_count: int
    amount: int
    status: str
    check_result: str | None = None

    model_config = ConfigDict(from_attributes=True)
