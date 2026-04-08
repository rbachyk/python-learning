import os

from dotenv import load_dotenv
from sqlalchemy import Column, Integer, String, create_engine, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.exc import IntegrityError

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Для SQLAlchemy потрібен URL у форматі postgresql+psycopg
SQLALCHEMY_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class OrmUser(Base):
    __tablename__ = "orm_users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    city = Column(String, nullable=False)

    projects = relationship("OrmProject", back_populates="user")

class OrmProject(Base):
    __tablename__ = "orm_projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    status = Column(String, nullable=False)

    user_id = Column(Integer, ForeignKey("orm_users.id"))

    user = relationship("OrmUser", back_populates="projects")

def main():
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()

    try:
        # створюємо користувача
        user = OrmUser(
            name="Bob",
            email="bob@test.com",
            city="Madrid",
        )
        # session.add(user)
        # session.commit()

        # створюємо проекти
        project1 = OrmProject(
            name="Backend System",
            status="active",
            user_id=user.id,
        )

        project2 = OrmProject(
            name="Data Pipeline",
            status="pending",
            user_id=user.id,
        )

        # session.add(project1)
        # session.add(project2)
        # session.commit()

        # отримуємо користувача
        db_user = session.query(OrmUser).filter_by(email="bob@test.com").first()

        print("User:", db_user.name)

        print("Projects:")
        for p in db_user.projects:
            print(p.name, p.status)

        project = session.query(OrmProject).first()

        print(project.name)
        print(project.user.name)

    finally:
        session.rollback()
        session.close()


if __name__ == "__main__":
    main()