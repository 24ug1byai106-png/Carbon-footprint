import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from models.database import Base

class CarbonCalculation(Base):
    __tablename__ = "carbon_calculations"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Inputs
    transport_mode = Column(String, nullable=False)
    distance_km = Column(Float, nullable=False)
    electricity_kwh = Column(Float, nullable=False)
    diet = Column(String, nullable=False)
    plastic_usage = Column(String, nullable=False)
    
    # Results
    total_carbon = Column(Float, nullable=False)
    breakdown_transport = Column(Float, nullable=False)
    breakdown_electricity = Column(Float, nullable=False)
    breakdown_diet = Column(Float, nullable=False)
    breakdown_plastic = Column(Float, nullable=False)
    grade = Column(String, nullable=False)
