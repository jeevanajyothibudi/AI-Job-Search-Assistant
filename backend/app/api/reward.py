from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.reward import Reward


router = APIRouter(
    prefix="/rewards",
    tags=["Rewards"]
)


RANKS = [
    ("E", 0),
    ("D", 100),
    ("C", 250),
    ("B", 500),
    ("A", 1000),
    ("S", 2000),
]


@router.get("/me")
def get_my_rewards(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    totals = db.query(
        func.coalesce(func.sum(Reward.xp), 0),
        func.coalesce(func.sum(Reward.bounty), 0),
        func.count(Reward.id)
    ).filter(
        Reward.user_id == current_user.id
    ).one()

    total_xp = int(totals[0])
    total_bounty = int(totals[1])
    achievements = int(totals[2])

    # Calculate level
    level = (total_xp // 100) + 1

    # Calculate hunter rank
    rank_index = 0

    for index, (_, required_xp) in enumerate(RANKS):
        if total_xp >= required_xp:
            rank_index = index

    current_rank, current_rank_xp = RANKS[rank_index]

    # Calculate next rank progress
    if rank_index < len(RANKS) - 1:
        next_rank, next_rank_xp = RANKS[rank_index + 1]

        xp_remaining = next_rank_xp - total_xp

        progress = round(
            (total_xp - current_rank_xp)
            / (next_rank_xp - current_rank_xp)
            * 100,
            2
        )

    else:
        next_rank = None
        next_rank_xp = None
        xp_remaining = 0
        progress = 100

    return {
        "total_xp": total_xp,
        "total_bounty": total_bounty,
        "level": level,
        "rank": current_rank,
        "next_rank": next_rank,
        "next_rank_xp": next_rank_xp,
        "xp_remaining": xp_remaining,
        "rank_progress": progress,
        "achievements": achievements
    }