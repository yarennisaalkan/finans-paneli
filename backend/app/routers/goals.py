from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.goal import Goal
from app.models.goal_contribution import GoalContribution
from app.models.user import User
from app.schemas.goal import (
    GoalContributionCreate,
    GoalContributionResponse,
    GoalCreate,
    GoalResponse,
    GoalUpdate,
)
from app.services.goal import goal_status

router = APIRouter(prefix="/api/goals", tags=["goals"])


def _get_owned_goal(db: Session, user: User, goal_id: int) -> Goal:
    goal = db.get(Goal, goal_id)
    if goal is None or goal.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hedef bulunamadı")
    return goal


def _assert_account_owned(db: Session, user: User, account_id: int) -> None:
    account = db.get(Account, account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")


def _to_response(db: Session, goal: Goal) -> GoalResponse:
    st = goal_status(db, goal)
    return GoalResponse(
        id=goal.id,
        name=goal.name,
        target_amount=goal.target_amount,
        linked_account_id=goal.linked_account_id,
        current_amount=st.current_amount,
        progress_ratio=st.progress_ratio,
        remaining_amount=st.remaining_amount,
        estimated_completion_date=st.estimated_completion_date,
    )


@router.get("", response_model=list[GoalResponse])
def list_goals(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[GoalResponse]:
    goals = db.execute(
        select(Goal).where(Goal.user_id == user.id).order_by(Goal.created_at)
    ).scalars().all()
    return [_to_response(db, g) for g in goals]


@router.post("", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
def create_goal(
    data: GoalCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GoalResponse:
    if data.linked_account_id is not None:
        _assert_account_owned(db, user, data.linked_account_id)
    goal = Goal(
        user_id=user.id,
        name=data.name,
        target_amount=data.target_amount,
        linked_account_id=data.linked_account_id,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return _to_response(db, goal)


@router.put("/{goal_id}", response_model=GoalResponse)
def update_goal(
    goal_id: int,
    data: GoalUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GoalResponse:
    goal = _get_owned_goal(db, user, goal_id)
    updates = data.model_dump(exclude_unset=True)
    if updates.get("linked_account_id") is not None:
        _assert_account_owned(db, user, updates["linked_account_id"])
    for key, value in updates.items():
        setattr(goal, key, value)
    db.commit()
    db.refresh(goal)
    return _to_response(db, goal)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    goal = _get_owned_goal(db, user, goal_id)
    db.query(GoalContribution).filter(GoalContribution.goal_id == goal.id).delete()
    db.delete(goal)
    db.commit()
    return None


@router.post(
    "/{goal_id}/contributions",
    response_model=GoalResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_contribution(
    goal_id: int,
    data: GoalContributionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GoalResponse:
    goal = _get_owned_goal(db, user, goal_id)
    db.add(GoalContribution(goal_id=goal.id, amount=data.amount, date=data.date, note=data.note))
    db.commit()
    return _to_response(db, goal)


@router.get("/{goal_id}/contributions", response_model=list[GoalContributionResponse])
def list_contributions(
    goal_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[GoalContribution]:
    goal = _get_owned_goal(db, user, goal_id)
    return list(
        db.execute(
            select(GoalContribution)
            .where(GoalContribution.goal_id == goal.id)
            .order_by(GoalContribution.date.desc())
        ).scalars().all()
    )
