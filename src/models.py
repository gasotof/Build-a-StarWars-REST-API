from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(80), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    favorites = relationship("Favorite", back_populates="user")

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username
        }


class Pokemon(db.Model):
    __tablename__ = "pokemon"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    type: Mapped[str] = mapped_column(String(50))
    attack: Mapped[int] = mapped_column(Integer)
    defense: Mapped[int] = mapped_column(Integer)

    favorites = relationship("Favorite", back_populates="pokemon")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "attack": self.attack,
            "defense": self.defense
        }


class Favorite(db.Model):
    __tablename__ = "favorite"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemon.id"), nullable=False)

    user = relationship("User", back_populates="favorites")
    pokemon = relationship("Pokemon", back_populates="favorites")

    __table_args__ = (
        db.UniqueConstraint("user_id", "pokemon_id", name="unique_user_pokemon"),
    )

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "pokemon": self.pokemon.serialize()
        }