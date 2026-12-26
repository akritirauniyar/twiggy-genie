from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from app.api.restaurant import router as restaurant_router
from app.api.dish import router as dish_router
from app.api.recommendation import router as recommendation_router
from app.api.cart import router as cart_router
from app.api.order import router as order_router
from app.api.agent import router as agent_router
from app.api.evaluation import router as evaluation_router
from app.api.user import router as user_router

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered Food Ordering Application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    restaurant_router,
    prefix="/api/restaurants",
    tags=["Restaurants"]
)

app.include_router(
    dish_router,
    prefix="/api/dishes",
    tags=["Dishes"]
)

app.include_router(
    recommendation_router,
    prefix="/api/recommendations",
    tags=["Recommendations"]
)

app.include_router(
    cart_router,
    prefix="/api/cart",
    tags=["Cart"]
)

app.include_router(
    order_router,
    prefix="/api/orders",
    tags=["Orders"]
)

app.include_router(
    agent_router,
    prefix="/api/agent",
    tags=["AI Agent"]
)

app.include_router(
    evaluation_router,
    prefix="/api/eval",
    tags=["Evaluation"]
)

app.include_router(
    user_router,
    prefix="/api/users",
    tags=["Users"]
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
