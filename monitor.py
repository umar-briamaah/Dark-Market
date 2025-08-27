import asyncio
import aiohttp
import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from loguru import logger
import schedule
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from config import Config, THREAT_CATEGORIES, MONITORING_KEYWORDS
from models import ThreatIncident, get_session, ThreatIncidentCreate
# from alerts import AlertManager

console = Console()

class ThreatMonitor:
    def __init__(self):
        self.session = get_session()
        # self.alert_manager = AlertManager()
        self.console = Console()
        
    async def scrape_source(self, url: str) -> List[Dict[str, Any]]:
        """Scrape a monitoring source for threat intelligence"""
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                async with session.get(url, headers=headers, timeout=30) as response:
                    if response.status == 200:
                        content = await response.text()
                        return self.parse_content(content, url)
                    else:
                        logger.warning(f"Failed to scrape {url}: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return []
    
    def parse_content(self, html_content: str, source_url: str) -> List[Dict[str, Any]]:
        """Parse HTML content to extract threat intelligence"""
        soup = BeautifulSoup(html_content, 'html.parser')
        threats = []
        
        # Look for common patterns in threat intelligence posts
        # This is a simplified parser - you'd want to customize based on specific sources
        
        # Look for posts with threat-related keywords
        for element in soup.find_all(['div', 'article', 'post']):
            text = element.get_text().lower()
            
            # Check if content contains threat keywords
            if any(keyword in text for keyword in MONITORING_KEYWORDS):
                threat_data = self.extract_threat_data(element, source_url)
                if threat_data:
                    threats.append(threat_data)
        
        return threats
    
    def extract_threat_data(self, element, source_url: str) -> Optional[Dict[str, Any]]:
        """Extract structured threat data from HTML element"""
        try:
            text = element.get_text()
            
            # Extract size information (e.g., "1.22 GB", "5.6GB")
            size_match = re.search(r'(\d+\.?\d*\s*[KMGT]?B)', text, re.IGNORECASE)
            size = size_match.group(1) if size_match else None
            
            # Extract author information
            author_match = re.search(r'author["\s]*:["\s]*([^"\n]+)', text, re.IGNORECASE)
            author = author_match.group(1).strip() if author_match else None
            
            # Extract views count
            views_match = re.search(r'(\d+)\s*views?', text, re.IGNORECASE)
            views = int(views_match.group(1)) if views_match else 0
            
            # Determine threat type and severity
            threat_type, severity = self.classify_threat(text)
            
            # Extract detection date
            date_match = re.search(r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4})', text)
            detection_date = None
            if date_match:
                try:
                    detection_date = datetime.strptime(date_match.group(1), "%d %b %Y")
                except:
                    detection_date = datetime.utcnow()
            
            return {
                "source": source_url,
                "content": text[:500],  # Limit content length
                "author": author,
                "detection_date": detection_date,
                "threat_type": threat_type,
                "severity": severity,
                "views": views,
                "size": size,
                "metadata": {
                    "raw_text": text[:1000],
                    "extracted_at": datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error extracting threat data: {str(e)}")
            return None
    
    def classify_threat(self, text: str) -> tuple[str, str]:
        """Classify threat type and severity based on content"""
        text_lower = text.lower()
        
        # Determine threat type
        threat_type = "unknown"
        severity = "LOW"
        
        for category, config in THREAT_CATEGORIES.items():
            if any(keyword in text_lower for keyword in config["keywords"]):
                threat_type = category
                severity = config["severity"]
                break
        
        # Additional severity logic
        if any(word in text_lower for word in ["critical", "urgent", "immediate"]):
            severity = "CRITICAL"
        elif any(word in text_lower for word in ["high", "severe", "major"]):
            severity = "HIGH"
        elif any(word in text_lower for word in ["medium", "moderate"]):
            severity = "MEDIUM"
        
        return threat_type, severity
    
    async def monitor_sources(self):
        """Monitor all configured sources for new threats"""
        console.print(Panel.fit("🔍 Starting Threat Intelligence Monitoring", style="bold blue"))
        
        all_threats = []
        
        for source in Config.MONITORING_SOURCES:
            console.print(f"📡 Monitoring: {source}")
            threats = await self.scrape_source(source)
            all_threats.extend(threats)
            
            if threats:
                console.print(f"✅ Found {len(threats)} potential threats")
            else:
                console.print("❌ No threats found")
            
            # Rate limiting
            await asyncio.sleep(2)
        
        # Process and store threats
        new_threats = await self.process_threats(all_threats)
        
        # Generate alerts for high-severity threats
        # if new_threats:
        #     await self.alert_manager.process_threats(new_threats)
        
        return new_threats
    
    async def process_threats(self, threats: List[Dict[str, Any]]) -> List[ThreatIncident]:
        """Process and store new threats in database"""
        new_threats = []
        
        for threat_data in threats:
            try:
                # Check if threat already exists
                existing = self.session.query(ThreatIncident).filter(
                    ThreatIncident.source == threat_data["source"],
                    ThreatIncident.content == threat_data["content"][:100]  # Check first 100 chars
                ).first()
                
                if not existing:
                    # Create new threat incident
                    incident = ThreatIncident(
                        source=threat_data["source"],
                        content=threat_data["content"],
                        author=threat_data["author"],
                        detection_date=threat_data["detection_date"] or datetime.utcnow(),
                        threat_type=threat_data["threat_type"],
                        severity=threat_data["severity"],
                        views=threat_data["views"],
                        size=threat_data["size"],
                        metadata=threat_data["metadata"]
                    )
                    
                    self.session.add(incident)
                    self.session.commit()
                    
                    new_threats.append(incident)
                    console.print(f"🆕 New threat detected: {threat_data['threat_type']} - {threat_data['severity']}")
                    
            except Exception as e:
                logger.error(f"Error processing threat: {str(e)}")
                self.session.rollback()
        
        return new_threats
    
    def display_threats(self, threats: List[ThreatIncident]):
        """Display threats in a formatted table"""
        if not threats:
            console.print("No threats to display")
            return
        
        table = Table(title="🔴 Detected Threats")
        table.add_column("ID", style="cyan")
        table.add_column("Type", style="magenta")
        table.add_column("Severity", style="red")
        table.add_column("Source", style="blue")
        table.add_column("Content", style="white")
        table.add_column("Views", style="yellow")
        table.add_column("Date", style="green")
        
        for threat in threats:
            table.add_row(
                str(threat.id),
                threat.threat_type,
                threat.severity,
                threat.source[:50] + "..." if len(threat.source) > 50 else threat.source,
                threat.content[:100] + "..." if len(threat.content) > 100 else threat.content,
                str(threat.views),
                threat.detection_date.strftime("%Y-%m-%d %H:%M")
            )
        
        console.print(table)
    
    async def run_monitoring_cycle(self):
        """Run a complete monitoring cycle"""
        try:
            console.print("🚀 Starting monitoring cycle...")
            new_threats = await self.monitor_sources()
            
            if new_threats:
                console.print(f"🎯 Monitoring cycle complete. Found {len(new_threats)} new threats.")
                self.display_threats(new_threats)
            else:
                console.print("✅ Monitoring cycle complete. No new threats detected.")
                
        except Exception as e:
            logger.error(f"Error in monitoring cycle: {str(e)}")
            console.print(f"❌ Monitoring cycle failed: {str(e)}")

def run_scheduled_monitoring():
    """Run monitoring on a schedule"""
    monitor = ThreatMonitor()
    
    # Schedule monitoring every 30 minutes
    schedule.every(30).minutes.do(lambda: asyncio.run(monitor.run_monitoring_cycle()))
    
    console.print("⏰ Scheduled monitoring started. Running every 30 minutes.")
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    # Run immediate monitoring
    monitor = ThreatMonitor()
    asyncio.run(monitor.run_monitoring_cycle())
