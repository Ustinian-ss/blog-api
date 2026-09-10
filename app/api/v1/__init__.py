"""API v1 routes."""

from fastapi import APIRouter

from app.api.v1 import auth, users, posts, categories, tags, comments

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(posts.router, prefix="/posts", tags=["Posts"])
router.include_router(categories.router, prefix="/categories", tags=["Categories"])
router.include_router(tags.router, prefix="/tags", tags=["Tags"])
router.include_router(comments.router, prefix="/comments", tags=["Comments"])