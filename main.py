#!/usr/bin/env python3
"""
Threat Intelligence System - Main Runner
A comprehensive system for monitoring data leaks and security threats
"""

import asyncio
import argparse
import signal
import sys
from pathlib import Path
from loguru import logger
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import Config
from monitor import ThreatMonitor
from alerts import AlertManager
from api import app
import uvicorn

console = Console()

class ThreatIntelligenceSystem:
    def __init__(self):
        self.monitor = None
        self.alert_manager = None
        self.running = False
        
    async def start(self):
        """Start the threat intelligence system"""
        console.print(Panel.fit(
            "🚀 Starting Threat Intelligence System",
            style="bold blue"
        ))
        
        try:
            # Initialize components
            self.monitor = ThreatMonitor()
            self.alert_manager = AlertManager()
            
            # Start monitoring
            await self.start_monitoring()
            
            # Start API server
            await self.start_api_server()
            
        except KeyboardInterrupt:
            console.print("\n🛑 Shutdown requested by user")
            await self.shutdown()
        except Exception as e:
            logger.error(f"System error: {str(e)}")
            await self.shutdown()
    
    async def start_monitoring(self):
        """Start the monitoring system"""
        console.print("📡 Starting threat monitoring...")
        
        # Run initial monitoring cycle
        await self.monitor.run_monitoring_cycle()
        
        # Schedule periodic monitoring
        asyncio.create_task(self.periodic_monitoring())
        
        console.print("✅ Monitoring system started")
    
    async def periodic_monitoring(self):
        """Run monitoring on a schedule"""
        while self.running:
            try:
                await asyncio.sleep(1800)  # 30 minutes
                if self.running:
                    console.print("🔄 Running scheduled monitoring cycle...")
                    await self.monitor.run_monitoring_cycle()
            except Exception as e:
                logger.error(f"Error in periodic monitoring: {str(e)}")
    
    async def start_api_server(self):
        """Start the FastAPI server"""
        console.print("🌐 Starting API server...")
        
        config = uvicorn.Config(
            app=app,
            host=Config.API_HOST,
            port=Config.API_PORT,
            log_level="info"
        )
        
        server = uvicorn.Server(config)
        
        # Start server in background
        asyncio.create_task(server.serve())
        
        console.print(f"✅ API server started on http://{Config.API_HOST}:{Config.API_PORT}")
        console.print("📊 Dashboard available at: http://localhost:8000")
    
    async def shutdown(self):
        """Shutdown the system gracefully"""
        console.print("🔄 Shutting down system...")
        self.running = False
        
        if self.monitor:
            # Cleanup monitoring
            pass
        
        if self.alert_manager:
            # Cleanup alerts
            pass
        
        console.print("✅ System shutdown complete")
        sys.exit(0)

def run_monitoring_only():
    """Run only the monitoring component"""
    console.print(Panel.fit("🔍 Running Threat Monitoring Only", style="bold green"))
    
    async def run():
        monitor = ThreatMonitor()
        await monitor.run_monitoring_cycle()
    
    asyncio.run(run())

def run_api_only():
    """Run only the API server"""
    console.print(Panel.fit("🌐 Running API Server Only", style="bold blue"))
    
    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=Config.DEBUG
    )

def run_alert_test():
    """Test the alert system"""
    console.print(Panel.fit("🔔 Testing Alert System", style="bold yellow"))
    
    async def test():
        alert_manager = AlertManager()
        await alert_manager.resend_failed_alerts()
        alert_manager.display_alert_summary()
    
    asyncio.run(test())

def show_system_info():
    """Display system configuration and status"""
    console.print(Panel.fit("ℹ️  System Information", style="bold cyan"))
    
    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("API Host", Config.API_HOST)
    table.add_row("API Port", str(Config.API_PORT))
    table.add_row("Database", Config.DATABASE_URL)
    table.add_row("Monitoring Sources", str(len(Config.MONITORING_SOURCES)))
    table.add_row("Alert Threshold Views", str(Config.ALERT_THRESHOLD_VIEWS))
    table.add_row("Alert Threshold Size", Config.ALERT_THRESHOLD_SIZE)
    table.add_row("Telegram Bot", "Configured" if Config.TELEGRAM_BOT_TOKEN else "Not Configured")
    table.add_row("Webhook", "Configured" if Config.WEBHOOK_URL else "Not Configured")
    
    console.print(table)
    
    console.print("\n📡 Monitoring Sources:")
    for source in Config.MONITORING_SOURCES:
        console.print(f"   • {source}")
    
    console.print("\n🔍 Monitoring Keywords:")
    for keyword in Config.MONITORING_KEYWORDS:
        console.print(f"   • {keyword}")
    
    console.print("\n🚨 Threat Categories:")
    for category, config in Config.THREAT_CATEGORIES.items():
        console.print(f"   • {category}: {config['severity']} ({config['color']})")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Threat Intelligence System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Run full system
  python main.py --monitor-only     # Run monitoring only
  python main.py --api-only         # Run API server only
  python main.py --test-alerts      # Test alert system
  python main.py --info             # Show system information
        """
    )
    
    parser.add_argument(
        "--monitor-only",
        action="store_true",
        help="Run only the monitoring component"
    )
    
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Run only the API server"
    )
    
    parser.add_argument(
        "--test-alerts",
        action="store_true",
        help="Test the alert system"
    )
    
    parser.add_argument(
        "--info",
        action="store_true",
        help="Show system information and configuration"
    )
    
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run scheduled monitoring (every 30 minutes)"
    )
    
    args = parser.parse_args()
    
    # Handle different run modes
    if args.info:
        show_system_info()
        return
    
    if args.test_alerts:
        run_alert_test()
        return
    
    if args.monitor_only:
        run_monitoring_only()
        return
    
    if args.api_only:
        run_api_only()
        return
    
    if args.schedule:
        console.print(Panel.fit("⏰ Running Scheduled Monitoring", style="bold magenta"))
        from monitor import run_scheduled_monitoring
        run_scheduled_monitoring()
        return
    
    # Run full system
    system = ThreatIntelligenceSystem()
    system.running = True
    
    # Setup signal handlers
    def signal_handler(signum, frame):
        console.print(f"\n🛑 Received signal {signum}")
        asyncio.create_task(system.shutdown())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the system
    asyncio.run(system.start())

if __name__ == "__main__":
    main()
