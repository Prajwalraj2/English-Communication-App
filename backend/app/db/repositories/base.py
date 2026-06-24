"""
Base Repository Pattern
=======================

WHAT IT IS:
-----------
A generic base repository class that provides standard CRUD (Create, Read,
Update, Delete) operations for SQLAlchemy models. It implements the
Repository Pattern - an abstraction layer between business logic and
data access.

WHY IT'S IMPORTANT:
-------------------
1. Code Reuse: Common database operations written once, used everywhere
2. Consistency: All data access follows the same patterns
3. Testability: Easy to mock for unit tests
4. Maintainability: Database logic isolated from business logic
5. Type Safety: Generic typing provides IDE autocomplete and type checking

WHAT IT DOES:
-------------
- Provides async CRUD operations for any SQLAlchemy model
- Handles common patterns: get by ID, get all, create, update, delete
- Supports pagination, filtering, and sorting
- Manages database sessions properly with async context

Design Decisions:
- Generic[ModelType] allows type-safe operations for any model
- All methods are async for non-blocking I/O
- Returns model instances, not dictionaries (conversion at API layer)
- Flush vs Commit: Repository flushes, service layer commits transaction
"""

from typing import Any, Generic, Sequence, TypeVar
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

# Generic type variable for SQLAlchemy models
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Generic Base Repository

    Provides standard CRUD operations for any SQLAlchemy model.
    Subclass this for model-specific repositories with custom queries.

    Usage:
        class UserRepository(BaseRepository[User]):
            def __init__(self, session: AsyncSession):
                super().__init__(User, session)

            async def get_by_email(self, email: str) -> User | None:
                # Custom method specific to User model
                ...
    """

    def __init__(self, model: type[ModelType], session: AsyncSession) -> None:
        """
        Initialize repository with model class and database session.

        Args:
            model: SQLAlchemy model class (e.g., User, Conversation)
            session: Async database session from dependency injection
        """
        self.model = model
        self.session = session

    async def get(self, id: int | UUID) -> ModelType | None:
        """
        Get a single record by primary key.

        Args:
            id: Primary key value (int or UUID)

        Returns:
            Model instance if found, None otherwise
        """
        return await self.session.get(self.model, id)

    async def get_or_raise(self, id: int | UUID) -> ModelType:
        """
        Get a single record by ID, raise exception if not found.

        Args:
            id: Primary key value

        Returns:
            Model instance

        Raises:
            ValueError: If record not found
        """
        instance = await self.get(id)
        if instance is None:
            raise ValueError(f"{self.model.__name__} with id {id} not found")
        return instance

    async def get_all(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        order_by: str | None = None,
        descending: bool = False,
    ) -> Sequence[ModelType]:
        """
        Get multiple records with pagination.

        Args:
            skip: Number of records to skip (offset)
            limit: Maximum number of records to return
            order_by: Column name to sort by
            descending: Sort in descending order if True

        Returns:
            List of model instances
        """
        query = select(self.model)

        # Apply ordering if specified
        if order_by and hasattr(self.model, order_by):
            order_column = getattr(self.model, order_by)
            query = query.order_by(
                order_column.desc() if descending else order_column
            )

        # Apply pagination
        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_ids(self, ids: list[int | UUID]) -> Sequence[ModelType]:
        """
        Get multiple records by their IDs.

        Args:
            ids: List of primary key values

        Returns:
            List of found model instances (may be fewer than requested)
        """
        if not ids:
            return []

        query = select(self.model).where(self.model.id.in_(ids))
        result = await self.session.execute(query)
        return result.scalars().all()

    async def create(self, **kwargs: Any) -> ModelType:
        """
        Create a new record.

        Args:
            **kwargs: Column values for the new record

        Returns:
            Created model instance with generated ID
        """
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.flush()  # Flush to get generated values (ID, etc.)
        await self.session.refresh(instance)  # Refresh to load relationships
        return instance

    async def create_many(self, items: list[dict[str, Any]]) -> Sequence[ModelType]:
        """
        Create multiple records in a single operation.

        Args:
            items: List of dictionaries with column values

        Returns:
            List of created model instances
        """
        instances = [self.model(**item) for item in items]
        self.session.add_all(instances)
        await self.session.flush()

        # Refresh all instances to load generated values
        for instance in instances:
            await self.session.refresh(instance)

        return instances

    async def update(
        self,
        instance: ModelType,
        **kwargs: Any,
    ) -> ModelType:
        """
        Update an existing record.

        Args:
            instance: Model instance to update
            **kwargs: Column values to update

        Returns:
            Updated model instance
        """
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)

        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def delete(self, instance: ModelType) -> None:
        """
        Delete a record.

        Args:
            instance: Model instance to delete
        """
        await self.session.delete(instance)
        await self.session.flush()

    async def delete_by_id(self, id: int | UUID) -> bool:
        """
        Delete a record by ID.

        Args:
            id: Primary key value

        Returns:
            True if deleted, False if not found
        """
        instance = await self.get(id)
        if instance:
            await self.delete(instance)
            return True
        return False

    async def count(self) -> int:
        """
        Count total number of records.

        Returns:
            Total count of records in the table
        """
        query = select(func.count()).select_from(self.model)
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def exists(self, id: int | UUID) -> bool:
        """
        Check if a record exists by ID.

        Args:
            id: Primary key value

        Returns:
            True if exists, False otherwise
        """
        instance = await self.get(id)
        return instance is not None
