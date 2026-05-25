from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime, String
from datetime import datetime
from src.infrastructure.database.database import Base

class Comment(Base):
    __tablename__ = "blog_comment"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("blog_post.id", ondelete="CASCADE"), nullable=False)
    author_id = Column(Integer, ForeignKey("auth_user.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    image = Column(String(255), nullable=True)

    def __repr__(self):
        return f"<Comment(id={self.id}, post_id={self.post_id})>"