from pydantic import BaseModel, Field


class QueryInput(BaseModel):
    user_query: str = Field(
        max_length=150, min_length=1, pattern=r"^[a-zA-Zа-яА-ЯёЁіІїЇєЄґҐ0-9 áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]+$"
    )
