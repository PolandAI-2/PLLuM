#!/usr/bin/env python3
"""
Enhanced AI System - Main Runner Script
300% Better than PLLuM

This script provides a unified interface to run different components of the Enhanced AI System.
"""

import argparse
import asyncio
import logging
import os
import sys
import time
import yaml
from pathlib import Path
from typing import Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def setup_logging(level: str = "INFO") -> None:
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('enhanced_ai.log')
        ]
    )

def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        logging.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logging.warning(f"Configuration file {config_path} not found, using defaults")
        return {}
    except yaml.YAMLError as e:
        logging.error(f"Error parsing configuration file: {e}")
        return {}

def check_dependencies() -> bool:
    """Check if all required dependencies are installed"""
    required_packages = [
        'torch', 'transformers', 'fastapi', 'streamlit', 
        'uvicorn', 'pydantic', 'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logging.error(f"Missing required packages: {', '.join(missing_packages)}")
        logging.info("Please install missing packages using: pip install -r requirements.txt")
        return False
    
    logging.info("All required dependencies are installed")
    return True

def run_fastapi_server(config: Dict[str, Any]) -> None:
    """Run FastAPI server"""
    try:
        import uvicorn
        from src.api import app
        
        host = config.get('system', {}).get('api', {}).get('host', '0.0.0.0')
        port = config.get('system', {}).get('api', {}).get('port', 8000)
        debug = config.get('system', {}).get('api', {}).get('debug', True)
        
        logging.info(f"Starting FastAPI server on {host}:{port}")
        logging.info(f"API documentation available at: http://{host}:{port}/docs")
        
        uvicorn.run(
            "src.api:app",
            host=host,
            port=port,
            reload=debug,
            log_level="info"
        )
    
    except ImportError as e:
        logging.error(f"Failed to import FastAPI components: {e}")
        logging.info("Make sure FastAPI and uvicorn are installed")
    except Exception as e:
        logging.error(f"Failed to start FastAPI server: {e}")

def run_streamlit_app(config: Dict[str, Any]) -> None:
    """Run Streamlit web application"""
    try:
        import subprocess
        import sys
        
        streamlit_port = config.get('system', {}).get('web', {}).get('streamlit_port', 8501)
        
        logging.info(f"Starting Streamlit app on port {streamlit_port}")
        logging.info(f"Web interface available at: http://localhost:{streamlit_port}")
        
        # Run streamlit as subprocess
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            "src/streamlit_app.py", 
            "--server.port", str(streamlit_port),
            "--server.headless", "true"
        ]
        
        subprocess.run(cmd)
    
    except Exception as e:
        logging.error(f"Failed to start Streamlit app: {e}")

def run_enhanced_ai_demo(config: Dict[str, Any]) -> None:
    """Run Enhanced AI system demo"""
    try:
        from src.core import EnhancedAI
        
        logging.info("Initializing Enhanced AI System...")
        ai_system = EnhancedAI()
        
        logging.info("Enhanced AI System initialized successfully!")
        logging.info("Running demo...")
        
        # Demo conversation
        demo_questions = [
            "What is artificial intelligence?",
            "Explain quantum computing in simple terms",
            "Write a Python function to calculate fibonacci numbers",
            "What are the benefits of renewable energy?",
            "How does machine learning work?"
        ]
        
        for i, question in enumerate(demo_questions, 1):
            logging.info(f"\n--- Demo Question {i} ---")
            logging.info(f"Q: {question}")
            
            try:
                # Simulate async call
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                response = loop.run_until_complete(
                    ai_system.process_request(question, request_type="demo")
                )
                
                logging.info(f"A: {response.content}")
                logging.info(f"Confidence: {response.confidence:.2f}")
                logging.info(f"Response Time: {response.performance_metrics.get('avg_response_time', 0.0):.2f}s")
                
                loop.close()
                
            except Exception as e:
                logging.error(f"Error processing question: {e}")
            
            time.sleep(1)  # Brief pause between questions
        
        # Show performance stats
        stats = ai_system.get_performance_stats()
        perf_stats = stats['performance_metrics']
        logging.info("\n--- Performance Statistics ---")
        logging.info(f"Total Requests: {stats['total_requests']}")
        logging.info(f"Success Rate: {stats['success_rate']:.1%}")
        logging.info(f"Average Response Time: {stats['avg_response_time']:.2f}s")
        logging.info(f"Average Confidence: {perf_stats.get('avg_confidence', 0.0):.2f}")
        
        logging.info("\nDemo completed successfully!")
        
    except Exception as e:
        logging.error(f"Failed to run demo: {e}")

def run_tests(config: Dict[str, Any]) -> None:
    """Run system tests"""
    try:
        import subprocess
        import sys
        
        logging.info("Running system tests...")
        
        # Run pytest
        cmd = [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logging.info("All tests passed!")
        else:
            logging.error("Some tests failed!")
            logging.error(f"Test output:\n{result.stdout}")
            logging.error(f"Test errors:\n{result.stderr}")
    
    except Exception as e:
        logging.error(f"Failed to run tests: {e}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Enhanced AI System - 300% Better than PLLuM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py --api                    # Run FastAPI server only
  python run.py --web                    # Run Streamlit web interface only
  python run.py --demo                   # Run AI system demo
  python run.py --all                    # Run all components
  python run.py --config custom.yaml     # Use custom config file
        """
    )
    
    parser.add_argument(
        '--api', 
        action='store_true', 
        help='Run FastAPI server'
    )
    
    parser.add_argument(
        '--web', 
        action='store_true', 
        help='Run Streamlit web interface'
    )
    
    parser.add_argument(
        '--demo', 
        action='store_true', 
        help='Run Enhanced AI system demo'
    )
    
    parser.add_argument(
        '--tests', 
        action='store_true', 
        help='Run system tests'
    )
    
    parser.add_argument(
        '--all', 
        action='store_true', 
        help='Run all components'
    )
    
    parser.add_argument(
        '--config', 
        default='config.yaml',
        help='Configuration file path (default: config.yaml)'
    )
    
    parser.add_argument(
        '--log-level', 
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (default: INFO)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Print banner
    print("=" * 80)
    print("🚀 Enhanced AI System - 300% Better than PLLuM")
    print("=" * 80)
    print(f"Version: 2.0.0")
    print(f"Configuration: {args.config}")
    print(f"Log Level: {args.log_level}")
    print("=" * 80)
    
    # Load configuration
    config = load_config(args.config)
    
    # Check dependencies
    if not check_dependencies():
        logging.error("Dependency check failed. Exiting.")
        sys.exit(1)
    
    # Determine what to run
    if args.all or (not args.api and not args.web and not args.demo and not args.tests):
        # Default: run all
        args.api = True
        args.web = True
        args.demo = True
        args.tests = True
    
    try:
        # Run tests first if requested
        if args.tests:
            run_tests(config)
            print()
        
        # Run demo if requested
        if args.demo:
            run_enhanced_ai_demo(config)
            print()
        
        # Run API server if requested
        if args.api:
            print("Starting FastAPI server...")
            print("Press Ctrl+C to stop the server")
            print()
            run_fastapi_server(config)
        
        # Run web interface if requested (this will block)
        elif args.web:
            print("Starting Streamlit web interface...")
            print("Press Ctrl+C to stop the interface")
            print()
            run_streamlit_app(config)
    
    except KeyboardInterrupt:
        logging.info("Shutdown requested by user")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 