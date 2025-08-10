"""
Basic tests for Enhanced AI System
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def test_imports():
    """Test that all modules can be imported"""
    try:
        from src.core import EnhancedAI
        from src.utils import PerformanceMetrics, ContextManager
        from src.models import MultiModalModel
        from src.reasoning import AdvancedReasoningEngine
        from src.learning import AdaptiveLearningSystem
        assert True
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")

def test_performance_metrics():
    """Test PerformanceMetrics class"""
    from src.utils import PerformanceMetrics
    
    metrics = PerformanceMetrics()
    assert metrics.total_requests == 0
    assert metrics.successful_requests == 0
    
    # Test update methods
    metrics.update_response_time(1.5)
    metrics.update_success(True)
    
    assert metrics.total_requests == 1
    assert metrics.successful_requests == 1
    assert metrics.avg_response_time == 1.5

def test_context_manager():
    """Test ContextManager class"""
    from src.utils import ContextManager
    
    cm = ContextManager()
    assert cm.max_context_size == 1000
    
    # Test enhance_context method
    context = {"user_id": "test"}
    enhanced = cm.enhance_context(context, "test input", "demo")
    
    assert enhanced["request_type"] == "demo"
    assert enhanced["input_type"] == "text"
    assert "timestamp" in enhanced

if __name__ == "__main__":
    pytest.main([__file__]) 