import sys
import os

# Add root folder to sys.path so app package can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
