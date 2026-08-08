from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Index
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Problem(Base):
    __tablename__ = "problems"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    issue: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text)
    bug_category: Mapped[str] = mapped_column(String(48), index=True)
    broken_function: Mapped[str] = mapped_column(String(64))
    difficulty: Mapped[str] = mapped_column(String(16), index=True)
    issue_precision: Mapped[str] = mapped_column(String(16), index=True)
    tier: Mapped[str] = mapped_column(String(16), default="easy", index=True)

    results: Mapped[list["ProblemResult"]] = relationship(
        back_populates="problem", cascade="all, delete-orphan"
    )


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    mode: Mapped[str] = mapped_column(String(16), default="loop")
    model: Mapped[str] = mapped_column(String(64))
    provider: Mapped[str] = mapped_column(String(32))
    temperature: Mapped[float] = mapped_column(Float, default=0.0)
    reasoning_effort: Mapped[str | None] = mapped_column(String(16), nullable=True)
    max_attempts: Mapped[int] = mapped_column(Integer, default=3)

    status: Mapped[str] = mapped_column(String(16), default="running", index=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    results: Mapped[list["ProblemResult"]] = relationship(
        back_populates="run", cascade="all, delete-orphan"
    )

    @property
    def solved_count(self) -> int:
        return sum(1 for r in self.results if r.solved)

    @property
    def solve_rate(self) -> float:
        return self.solved_count / len(self.results) if self.results else 0.0


class ProblemResult(Base):
    __tablename__ = "problem_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"))
    problem_id: Mapped[str] = mapped_column(ForeignKey("problems.id"))

    solved: Mapped[bool] = mapped_column(Boolean, index=True)
    attempts_used: Mapped[int] = mapped_column(Integer)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    duration_s: Mapped[float] = mapped_column(Float, default=0.0)
    localization_correct: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    run: Mapped["Run"] = relationship(back_populates="results")
    problem: Mapped["Problem"] = relationship(back_populates="results")
    attempts: Mapped[list["Attempt"]] = relationship(
        back_populates="result",
        cascade="all, delete-orphan",
        order_by="Attempt.number",
    )


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    result_id: Mapped[int] = mapped_column(
        ForeignKey("problem_results.id", ondelete="CASCADE")
    )

    number: Mapped[int] = mapped_column(Integer)
    succeeded: Mapped[bool] = mapped_column(Boolean)
    patch: Mapped[str] = mapped_column(Text, default="")

    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    latency_s: Mapped[float] = mapped_column(Float, default=0.0)

    tests_passed: Mapped[int] = mapped_column(Integer, default=0)
    tests_total: Mapped[int] = mapped_column(Integer, default=0)

    result: Mapped["ProblemResult"] = relationship(back_populates="attempts")
    error: Mapped["ErrorRecord | None"] = relationship(
        back_populates="attempt", cascade="all, delete-orphan", uselist=False
    )


class ErrorRecord(Base):
    __tablename__ = "errors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("attempts.id", ondelete="CASCADE")
    )

    kind: Mapped[str] = mapped_column(String(32), index=True)
    detail: Mapped[str] = mapped_column(Text, default="")
    failed_tests: Mapped[str] = mapped_column(Text, default="")
    raw_output: Mapped[str] = mapped_column(Text, default="")

    attempt: Mapped["Attempt"] = relationship(back_populates="error")


Index("ix_result_run_solved", ProblemResult.run_id, ProblemResult.solved)
