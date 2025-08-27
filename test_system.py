#!/usr/bin/env python3
"""
Test script for the Threat Intelligence System
Run this to verify all components are working correctly
"""

import asyncio
import sys
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

async def test_config():
    """Test configuration loading"""
    console.print("🔧 Testing Configuration...")
    
    try:
        from config import Config
        console.print("✅ Configuration loaded successfully")
        
        # Display key config values
        table = Table(title="Configuration Values")
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("API Host", Config.API_HOST)
        table.add_row("API Port", str(Config.API_PORT))
        table.add_row("Database URL", Config.DATABASE_URL)
        table.add_row("Monitoring Sources", str(len(Config.MONITORING_SOURCES)))
        table.add_row("Keywords", str(len(Config.MONITORING_KEYWORDS)))
        
        console.print(table)
        return True
        
    except Exception as e:
        console.print(f"❌ Configuration test failed: {str(e)}")
        return False

async def test_database():
    """Test database connection and models"""
    console.print("🗄️  Testing Database...")
    
    try:
        from models import get_database, ThreatIncident
        
        # Test database connection
        engine = get_database()
        console.print("✅ Database connection successful")
        
        # Test model creation
        from sqlalchemy.orm import sessionmaker
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Test query
        count = session.query(ThreatIncident).count()
        console.print(f"✅ Database query successful. Current threats: {count}")
        
        session.close()
        return True
        
    except Exception as e:
        console.print(f"❌ Database test failed: {str(e)}")
        return False

async def test_monitor():
    """Test monitoring system"""
    console.print("📡 Testing Monitoring System...")
    
    try:
        from monitor import ThreatMonitor
        
        monitor = ThreatMonitor()
        console.print("✅ Monitor initialized successfully")
        
        # Test threat classification
        test_text = "Data leak detected: 1.5GB of user credentials stolen"
        threat_type, severity = monitor.classify_threat(test_text)
        console.print(f"✅ Threat classification: {threat_type} - {severity}")
        
        return True
        
    except Exception as e:
        console.print(f"❌ Monitor test failed: {str(e)}")
        return False

async def test_alerts():
    """Test alert system"""
    console.print("🔔 Testing Alert System...")
    
    try:
        from alerts import AlertManager
        
        alert_manager = AlertManager()
        console.print("✅ Alert manager initialized successfully")
        
        # Test alert creation
        from models import ThreatIncident
        test_threat = ThreatIncident(
            source="https://test.com",
            content="Test threat for alert testing",
            threat_type="test",
            severity="HIGH"
        )
        
        should_alert = alert_manager.should_alert(test_threat)
        console.print(f"✅ Alert logic test: {should_alert}")
        
        return True
        
    except Exception as e:
        console.print(f"❌ Alert test failed: {str(e)}")
        return False

async def test_api():
    """Test API components"""
    console.print("🌐 Testing API Components...")
    
    try:
        from api import app
        
        # Test that app can be created
        console.print("✅ FastAPI app created successfully")
        
        # Check routes
        routes = [route.path for route in app.routes]
        console.print(f"✅ API routes loaded: {len(routes)} routes")
        
        return True
        
    except Exception as e:
        console.print(f"❌ API test failed: {str(e)}")
        return False

async def run_all_tests():
    """Run all system tests"""
    console.print(Panel.fit("🧪 Running System Tests", style="bold blue"))
    
    tests = [
        ("Configuration", test_config),
        ("Database", test_database),
        ("Monitoring", test_monitor),
        ("Alerts", test_alerts),
        ("API", test_api)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            console.print(f"❌ {test_name} test crashed: {str(e)}")
            results.append((test_name, False))
    
    # Display results summary
    console.print("\n" + "="*50)
    console.print("📊 Test Results Summary")
    console.print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        console.print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    console.print("="*50)
    console.print(f"Overall: {passed}/{total} tests passed")
    
    if passed == total:
        console.print(Panel.fit("🎉 All tests passed! System is ready to run.", style="bold green"))
        return True
    else:
        console.print(Panel.fit("⚠️  Some tests failed. Check the errors above.", style="bold red"))
        return False

def main():
    """Main test runner"""
    try:
        success = asyncio.run(run_all_tests())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        console.print("\n🛑 Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Testing failed with error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
