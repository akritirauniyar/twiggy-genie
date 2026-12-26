
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List

from app.services.recommendation_service import recommend_dishes

router = APIRouter()


class RecommendationRequest(BaseModel):
    city: Optional[str] = None
    diet: Optional[str] = None
    allergens: List[str] = []
    jain_only: bool = False
    max_price: Optional[float] = None
    min_spice: Optional[int] = None


@router.post("/")
def get_recommendations(request: RecommendationRequest):
    results = recommend_dishes(
        city=request.city,
        diet=request.diet,
        allergens=request.allergens,
        jain_only=request.jain_only,
        max_price=request.max_price,
        min_spice=request.min_spice
    )

    return {
        "success": True,
        "count": len(results),
        "recommendations": results[:10]
    }
