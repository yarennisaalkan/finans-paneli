from pydantic import BaseModel


class DeleteResultResponse(BaseModel):
    deleted_count: int
