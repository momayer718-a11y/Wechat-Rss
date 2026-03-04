from  .base import Base,Column,String,Integer,DateTime,Text,DATA_STATUS
from sqlalchemy import Index

class ArticleBase(Base):
    from_attributes = True
    __tablename__ = 'articles'
    id = Column(String(255), primary_key=True)
    mp_id = Column(String(255), index=True)  # 添加单列索引
    title = Column(String(1000))
    pic_url = Column(String(500))
    url=Column(String(500))
    description=Column(Text)
    status = Column(Integer, default=1, index=True)  # 添加单列索引
    publish_time = Column(Integer, index=True)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)  
    is_export = Column(Integer)
    is_read = Column(Integer, default=0)
    
    # 添加复合索引以优化常见查询
    __table_args__ = (
        Index('idx_article_mp_status', 'mp_id', 'status'),
        Index('idx_article_publish_status', 'publish_time', 'status'),
        Index('idx_article_mp_publish', 'mp_id', 'publish_time'),
    )
class Article(ArticleBase):
    content = Column(Text)
    
    def to_dict(self):
        """将Article对象转换为字典"""
        return {
            'id': self.id,
            'mp_id': self.mp_id,
            'title': self.title,
            'pic_url': self.pic_url,
            'url': self.url,
            'description': self.description,
            'content': self.content,
            'status': self.status,
            'publish_time': self.publish_time,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_export': self.is_export,
            'is_read': self.is_read
        }
