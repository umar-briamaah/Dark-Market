#!/usr/bin/env python3
"""
Demo script for the Threat Intelligence System
This script demonstrates the system's capabilities with sample data
"""

import asyncio
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import Config
from models import get_session, ThreatIncident, Alert
from monitor import ThreatMonitor

console = Console()

async def create_sample_data():
    """Create sample threat data for demonstration"""
    console.print("📊 Creating Sample Threat Data...")
    
    session = get_session()
    
    # Sample threats based on the images you showed
    sample_threats = [
        {
            "source": "https://htdark.com/index.php",
            "content": "myah rodriguez | 1.22 GB data leak detected",
            "author": "WatsKOK",
            "threat_type": "data_leak",
            "severity": "HIGH",
            "views": 31,
            "size": "1.22 GB"
        },
        {
            "source": "https://htdark.com/index.php",
            "content": "shy charlotte | 6.18 GB personal information breach",
            "author": "WatsKOK",
            "threat_type": "data_leak",
            "severity": "CRITICAL",
            "views": 36,
            "size": "6.18 GB"
        },
        {
            "source": "https://htdark.com/index.php",
            "content": "brazillian booty babe | 2.05 GB credentials stolen",
            "author": "WatsKOK",
            "threat_type": "credentials",
            "severity": "HIGH",
            "views": 41,
            "size": "2.05 GB"
        },
        {
            "source": "https://darkforums.st",
            "content": "Info Stealer - 7108 PCs Logs Fresh!",
            "author": "txtlog_alien",
            "threat_type": "malware",
            "severity": "CRITICAL",
            "views": 35,
            "size": "Unknown"
        },
        {
            "source": "https://ransomware.live",
            "content": "Qilin has just published a new victim : syncadd.com",
            "author": "Qilin Group",
            "threat_type": "ransomware",
            "severity": "CRITICAL",
            "views": 16,
            "size": "Unknown"
        },
        {
            "source": "https://ransomware.live",
            "content": "Qilin has just published a new victim : northernconstruction.com",
            "author": "Qilin Group",
            "threat_type": "ransomware",
            "severity": "CRITICAL",
            "views": 15,
            "size": "Unknown"
        },
        {
            "source": "https://ransomware.live",
            "content": "Qilin has just published a new victim : bvasd.net",
            "author": "Qilin Group",
            "threat_type": "ransomware",
            "severity": "CRITICAL",
            "views": 12,
            "size": "Unknown"
        }
    ]
    
    # Create threats with different dates
    base_date = datetime.utcnow() - timedelta(days=7)
    
    for i, threat_data in enumerate(sample_threats):
        threat = ThreatIncident(
            source=threat_data["source"],
            content=threat_data["content"],
            author=threat_data["author"],
            detection_date=base_date + timedelta(days=i),
            threat_type=threat_data["threat_type"],
            severity=threat_data["severity"],
            views=threat_data["views"],
            size=threat_data["size"],
            metadata={
                "demo": True,
                "created_at": datetime.utcnow().isoformat()
            }
        )
        
        session.add(threat)
    
    # Create sample alerts
    for i in range(3):
        alert = Alert(
            incident_id=i + 1,
            alert_type="threat_detected",
            message=f"Sample alert {i + 1} for demonstration purposes",
            severity="HIGH",
            sent=True,
            sent_at=datetime.utcnow() - timedelta(hours=i)
        )
        session.add(alert)
    
    try:
        session.commit()
        console.print(f"✅ Created {len(sample_threats)} sample threats and 3 alerts")
        return True
    except Exception as e:
        console.print(f"❌ Error creating sample data: {str(e)}")
        session.rollback()
        return False
    finally:
        session.close()

async def demonstrate_monitoring():
    """Demonstrate the monitoring system"""
    console.print("🔍 Demonstrating Monitoring System...")
    
    try:
        monitor = ThreatMonitor()
        
        # Show threat classification
        test_texts = [
            "Data leak detected: 1.5GB of user credentials stolen",
            "Ransomware attack on company infrastructure",
            "Malware samples available for download",
            "Stolen credit card data for sale"
        ]
        
        table = Table(title="Threat Classification Examples")
        table.add_column("Input Text", style="white")
        table.add_column("Threat Type", style="cyan")
        table.add_column("Severity", style="red")
        
        for text in test_texts:
            threat_type, severity = monitor.classify_threat(text)
            table.add_row(text[:50] + "...", threat_type, severity)
        
        console.print(table)
        return True
        
    except Exception as e:
        console.print(f"❌ Monitoring demonstration failed: {str(e)}")
        return False

async def show_database_stats():
    """Show current database statistics"""
    console.print("📈 Database Statistics...")
    
    try:
        session = get_session()
        
        # Count threats by type
        threats_by_type = {}
        threats = session.query(ThreatIncident).all()
        
        for threat in threats:
            threats_by_type[threat.threat_type] = threats_by_type.get(threat.threat_type, 0) + 1
        
        # Count threats by severity
        threats_by_severity = {}
        for threat in threats:
            threats_by_severity[threat.severity] = threats_by_severity.get(threat.severity, 0) + 1
        
        # Display statistics
        stats_table = Table(title="Current Database Statistics")
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Count", style="white")
        
        stats_table.add_row("Total Threats", str(len(threats)))
        stats_table.add_row("Total Alerts", str(session.query(Alert).count()))
        stats_table.add_row("Sent Alerts", str(session.query(Alert).filter(Alert.sent == True).count()))
        stats_table.add_row("Pending Alerts", str(session.query(Alert).filter(Alert.sent == False).count()))
        
        console.print(stats_table)
        
        # Show threats by type
        type_table = Table(title="Threats by Type")
        type_table.add_column("Type", style="cyan")
        type_table.add_column("Count", style="white")
        
        for threat_type, count in threats_by_type.items():
            type_table.add_row(threat_type, str(count))
        
        console.print(type_table)
        
        # Show threats by severity
        severity_table = Table(title="Threats by Severity")
        severity_table.add_column("Severity", style="red")
        severity_table.add_column("Count", style="white")
        
        for severity, count in threats_by_severity.items():
            severity_table.add_row(severity, str(count))
        
        console.print(severity_table)
        
        session.close()
        return True
        
    except Exception as e:
        console.print(f"❌ Database stats failed: {str(e)}")
        return False

async def demonstrate_api_endpoints():
    """Show available API endpoints"""
    console.print("🌐 API Endpoints...")
    
    try:
        from api import app
        
        endpoints_table = Table(title="Available API Endpoints")
        endpoints_table.add_column("Method", style="cyan")
        endpoints_table.add_column("Endpoint", style="white")
        endpoints_table.add_column("Description", style="green")
        
        for route in app.routes:
            if hasattr(route, 'methods'):
                methods = ', '.join(route.methods)
                endpoints_table.add_row(methods, route.path, getattr(route, 'summary', 'No description'))
        
        console.print(endpoints_table)
        return True
        
    except Exception as e:
        console.print(f"❌ API endpoints demonstration failed: {str(e)}")
        return False

async def run_demo():
    """Run the complete demonstration"""
    console.print(Panel.fit("🎭 Threat Intelligence System Demo", style="bold blue"))
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        # Step 1: Create sample data
        task1 = progress.add_task("Creating sample data...", total=None)
        await create_sample_data()
        progress.update(task1, completed=True)
        
        # Step 2: Show monitoring capabilities
        task2 = progress.add_task("Demonstrating monitoring...", total=None)
        await demonstrate_monitoring()
        progress.update(task2, completed=True)
        
        # Step 3: Show database statistics
        task3 = progress.add_task("Showing database stats...", total=None)
        await show_database_stats()
        progress.update(task3, completed=True)
        
        # Step 4: Show API endpoints
        task4 = progress.add_task("Showing API endpoints...", total=None)
        await demonstrate_api_endpoints()
        progress.update(task4, completed=True)
    
    console.print("\n" + "="*60)
    console.print("🎉 Demo Complete!")
    console.print("="*60)
    console.print("\nNext steps:")
    console.print("1. Run 'python main.py --info' to see system configuration")
    console.print("2. Run 'python main.py' to start the full system")
    console.print("3. Open http://localhost:8000 in your browser")
    console.print("4. Run 'python test_system.py' to verify everything works")
    
    console.print("\n🚨 Remember: This system monitors real threats. Use responsibly!")

def main():
    """Main demo runner"""
    try:
        asyncio.run(run_demo())
    except KeyboardInterrupt:
        console.print("\n🛑 Demo interrupted by user")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Demo failed with error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
