"""
Utility classes for Enhanced AI System
"""

import time
import json
import logging
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import asyncio
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """Comprehensive performance tracking for the AI system"""
    
    # Response time metrics
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_response_time: float = 0.0
    min_response_time: float = float('inf')
    max_response_time: float = 0.0
    
    # Quality metrics
    avg_confidence: float = 0.0
    avg_user_satisfaction: float = 0.0
    context_hit_rate: float = 0.0
    
    # Resource usage
    memory_usage: float = 0.0
    cpu_usage: float = 0.0
    gpu_usage: float = 0.0
    
    # Learning metrics
    learning_iterations: int = 0
    improvement_rate: float = 0.0
    
    # Timestamps
    start_time: datetime = field(default_factory=datetime.now)
    last_request_time: Optional[datetime] = None
    
    # Detailed tracking
    response_times: deque = field(default_factory=lambda: deque(maxlen=1000))
    confidence_scores: deque = field(default_factory=lambda: deque(maxlen=1000))
    error_logs: List[Dict[str, Any]] = field(default_factory=list)
    
    def update_response_time(self, response_time: float):
        """Update response time metrics"""
        self.total_requests += 1
        self.response_times.append(response_time)
        
        # Update running averages
        if self.total_requests == 1:
            self.avg_response_time = response_time
            self.min_response_time = response_time
            self.max_response_time = response_time
        else:
            self.avg_response_time = (
                (self.avg_response_time * (self.total_requests - 1) + response_time) 
                / self.total_requests
            )
            self.min_response_time = min(self.min_response_time, response_time)
            self.max_response_time = max(self.max_response_time, response_time)
        
        self.last_request_time = datetime.now()
    
    def update(self, response_time: float, success: bool = True):
        """Update metrics with response time and success status"""
        self.update_response_time(response_time)
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
    
    def get_current(self) -> Dict[str, Any]:
        """Get current performance metrics (alias for get_stats)"""
        return self.get_stats()
    
    def update_success(self, success: bool = True):
        """Update success/failure metrics"""
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
    
    def update_confidence(self, confidence: float):
        """Update confidence metrics"""
        self.confidence_scores.append(confidence)
        
        if len(self.confidence_scores) == 1:
            self.avg_confidence = confidence
        else:
            self.avg_confidence = (
                (self.avg_confidence * (len(self.confidence_scores) - 1) + confidence) 
                / len(self.confidence_scores)
            )
    
    def log_error(self, error: str, context: Dict[str, Any]):
        """Log error with context"""
        self.failed_requests += 1
        self.error_logs.append({
            'timestamp': datetime.now().isoformat(),
            'error': error,
            'context': context
        })
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        uptime = datetime.now() - self.start_time
        
        # Ensure JSON-compatible values
        def safe_float(value):
            """Convert float values to JSON-safe alternatives"""
            if isinstance(value, float):
                if value == float('inf'):
                    return 999999.0  # Large finite number
                elif value == float('-inf'):
                    return -999999.0  # Large negative finite number
                elif value != value:  # NaN check
                    return 0.0
            return value
        
        return {
            'uptime_seconds': uptime.total_seconds(),
            'total_requests': self.total_requests,
            'successful_requests': self.successful_requests,
            'failed_requests': self.failed_requests,
            'success_rate': self.successful_requests / max(self.total_requests, 1),
            'avg_response_time': safe_float(self.avg_response_time),
            'min_response_time': safe_float(self.min_response_time),
            'max_response_time': safe_float(self.max_response_time),
            'avg_confidence': safe_float(self.avg_confidence),
            'avg_user_satisfaction': safe_float(self.avg_user_satisfaction),
            'context_hit_rate': safe_float(self.context_hit_rate),
            'learning_iterations': self.learning_iterations,
            'improvement_rate': safe_float(self.improvement_rate),
            'requests_per_minute': safe_float(self._calculate_requests_per_minute())
        }
    
    def _calculate_requests_per_minute(self) -> float:
        """Calculate requests per minute"""
        if self.total_requests == 0:
            return 0.0
        
        uptime_minutes = (datetime.now() - self.start_time).total_seconds() / 60
        return self.total_requests / max(uptime_minutes, 1)
    
    def reset(self):
        """Reset all metrics"""
        self.__init__()

class ContextManager:
    """Advanced context management for maintaining conversation state and memory"""
    
    def __init__(self, max_context_size: int = 1000, max_memory_age: int = 3600):
        self.max_context_size = max_context_size
        self.max_memory_age = max_memory_age  # seconds
        
        # Context storage
        self.conversation_history: deque = deque(maxlen=max_context_size)
        self.user_preferences: Dict[str, Any] = {}
        self.session_data: Dict[str, Any] = {}
        self.global_knowledge: Dict[str, Any] = {}
        
        # Memory management
        self.short_term_memory: deque = deque(maxlen=100)
        self.long_term_memory: Dict[str, Any] = {}
        self.memory_access_patterns: Dict[str, int] = defaultdict(int)
        
        # Context relevance scoring
        self.context_relevance_scores: Dict[str, float] = {}
        
        # Timestamps for memory management
        self.memory_timestamps: Dict[str, datetime] = {}
        
        logger.info("Context Manager initialized")
    
    async def add_context(self, context_id: str, context_data: Dict[str, Any], 
                         relevance_score: float = 1.0):
        """Add new context with relevance scoring"""
        timestamp = datetime.now()
        
        context_entry = {
            'id': context_id,
            'data': context_data,
            'timestamp': timestamp,
            'relevance_score': relevance_score,
            'access_count': 0
        }
        
        self.conversation_history.append(context_entry)
        self.context_relevance_scores[context_id] = relevance_score
        self.memory_timestamps[context_id] = timestamp
        
        # Update memory access patterns
        self.memory_access_patterns[context_id] += 1
        
        # Clean up old memories
        await self._cleanup_old_memories()
    
    async def get_relevant_context(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Retrieve most relevant context for a given query"""
        relevant_contexts = []
        
        for context in self.conversation_history:
            # Calculate relevance based on multiple factors
            relevance = self._calculate_relevance(context, query)
            
            if relevance > 0.1:  # Minimum relevance threshold
                relevant_contexts.append({
                    'context': context,
                    'relevance': relevance
                })
        
        # Sort by relevance and return top results
        relevant_contexts.sort(key=lambda x: x['relevance'], reverse=True)
        return relevant_contexts[:max_results]
    
    def _calculate_relevance(self, context: Dict[str, Any], query: str) -> float:
        """Calculate context relevance using multiple factors"""
        base_relevance = context.get('relevance_score', 0.5)
        access_count = context.get('access_count', 0)
        age_factor = self._calculate_age_factor(context.get('timestamp'))
        
        # Boost relevance for frequently accessed contexts
        access_boost = min(access_count * 0.1, 0.5)
        
        # Reduce relevance for old contexts
        age_penalty = age_factor * 0.3
        
        final_relevance = base_relevance + access_boost - age_penalty
        return max(0.0, min(1.0, final_relevance))
    
    def _calculate_age_factor(self, timestamp: datetime) -> float:
        """Calculate age factor for context relevance"""
        if not timestamp:
            return 1.0
        
        age_seconds = (datetime.now() - timestamp).total_seconds()
        age_factor = min(age_seconds / self.max_memory_age, 1.0)
        return age_factor
    
    async def update_user_preferences(self, user_id: str, preferences: Dict[str, Any]):
        """Update user preferences and learning patterns"""
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = {}
        
        self.user_preferences[user_id].update(preferences)
        
        # Store in long-term memory
        self.long_term_memory[f"user_prefs_{user_id}"] = {
            'preferences': preferences,
            'timestamp': datetime.now(),
            'access_count': 0
        }
    
    async def get_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """Retrieve user preferences"""
        prefs = self.user_preferences.get(user_id, {})
        
        # Update access count for long-term memory
        memory_key = f"user_prefs_{user_id}"
        if memory_key in self.long_term_memory:
            self.long_term_memory[memory_key]['access_count'] += 1
        
        return prefs
    
    def enhance_context(self, context: Dict[str, Any], input_data: Any, request_type: str = "general") -> Dict[str, Any]:
        """Enhance context with additional information and relevance scoring"""
        enhanced = context.copy()
        
        # Add request type and timestamp
        enhanced['request_type'] = request_type
        enhanced['timestamp'] = datetime.now().isoformat()
        
        # Add input data summary
        if isinstance(input_data, str):
            enhanced['input_type'] = 'text'
            enhanced['input_length'] = len(input_data)
        elif isinstance(input_data, dict):
            enhanced['input_type'] = 'multi_modal'
            enhanced['input_keys'] = list(input_data.keys())
        
        # Add relevant historical context
        if self.conversation_history:
            # Get most recent relevant context
            recent_contexts = list(self.conversation_history)[-5:]  # Last 5 contexts
            enhanced['recent_contexts'] = [
                {
                    'id': ctx['id'],
                    'relevance': ctx.get('relevance_score', 0.5),
                    'timestamp': ctx['timestamp'].isoformat()
                }
                for ctx in recent_contexts
            ]
        
        # Add user preferences if available
        if 'user_id' in context:
            user_prefs = self.user_preferences.get(context['user_id'], {})
            enhanced['user_preferences'] = user_prefs
        
        return enhanced
    
    async def _cleanup_old_memories(self):
        """Clean up old and unused memories"""
        current_time = datetime.now()
        keys_to_remove = []
        
        for key, timestamp in self.memory_timestamps.items():
            age_seconds = (current_time - timestamp).total_seconds()
            
            if age_seconds > self.max_memory_age:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.memory_timestamps[key]
            if key in self.context_relevance_scores:
                del self.context_relevance_scores[key]
    
    def get_context_stats(self) -> Dict[str, Any]:
        """Get context management statistics"""
        return {
            'total_contexts': len(self.conversation_history),
            'user_preferences_count': len(self.user_preferences),
            'long_term_memories': len(self.long_term_memory),
            'context_relevance_scores': len(self.context_relevance_scores),
            'memory_access_patterns': dict(self.memory_access_patterns)
        }
    
    def clear_context(self):
        """Clear all context data"""
        self.conversation_history.clear()
        self.user_preferences.clear()
        self.session_data.clear()
        self.short_term_memory.clear()
        self.long_term_memory.clear()
        self.context_relevance_scores.clear()
        self.memory_timestamps.clear()
        self.memory_access_patterns.clear() 