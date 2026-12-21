from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.reward import Reward


REWARD_RULES = {
    "Saved": {"xp": 10, "bounty": 1000},
    "Applied": {"xp": 50, "bounty": 5000},
    "Interview": {"xp": 100, "bounty": 10000},
    "Offered": {"xp": 500, "bounty": 50000},
}


def award_reward(
    db: Session,
    user_id: int,
    job_id: int,
    action: str
):
    reward = REWARD_RULES.get(action)

    if reward is None:
        return None

    statement = insert(Reward).values(
        user_id=user_id,
        job_id=job_id,
        action=action,
        xp=reward["xp"],
        bounty=reward["bounty"]
    )

    statement = statement.on_conflict_do_nothing(
        constraint="unique_job_reward"
    ).returning(Reward.id)

    reward_id = db.execute(statement).scalar_one_or_none()

    if reward_id is None:
        return None

    return {
        "action": action,
        "xp": reward["xp"],
        "bounty": reward["bounty"]
    }