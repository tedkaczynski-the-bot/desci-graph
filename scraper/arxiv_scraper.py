#!/usr/bin/env python3
"""
ArXiv API Scraper for DeSci Knowledge Graph

Fetches recent AI research papers and metadata for Neo4j ingestion.
Rate limited and respectful of ArXiv's policies.
"""

import asyncio
import aiohttp
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import time
import json
from pathlib import Path

class ArxivScraper:
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.rate_limit_delay = 3.0  # ArXiv requires 3+ second delays
        
    async def query_arxiv(self, session, search_query, start=0, max_results=100):
        """Query ArXiv API with rate limiting."""
        params = {
            'search_query': search_query,
            'start': start,
            'max_results': max_results,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending'
        }
        
        await asyncio.sleep(self.rate_limit_delay)
        
        async with session.get(self.base_url, params=params) as response:
            if response.status == 200:
                return await response.text()
            else:
                raise Exception(f"ArXiv API error: {response.status}")
    
    def parse_arxiv_response(self, xml_content):
        """Parse ArXiv XML response into structured data."""
        root = ET.fromstring(xml_content)
        papers = []
        
        # ArXiv uses Atom namespace
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        for entry in root.findall('atom:entry', ns):
            paper = {
                'arxiv_id': entry.find('atom:id', ns).text.split('/')[-1],
                'title': entry.find('atom:title', ns).text.strip(),
                'abstract': entry.find('atom:summary', ns).text.strip(),
                'authors': [author.find('atom:name', ns).text 
                           for author in entry.findall('atom:author', ns)],
                'categories': [cat.get('term') 
                              for cat in entry.findall('atom:category', ns)],
                'submitted': entry.find('atom:published', ns).text,
                'updated': entry.find('atom:updated', ns).text
            }
            papers.append(paper)
        
        return papers
    
    async def fetch_papers(self, categories=['cs.AI', 'cs.LG', 'cs.CL'], days_back=30):
        """Fetch recent papers from specified categories."""
        # Build search query for multiple categories
        since_date = datetime.now() - timedelta(days=days_back)
        date_str = since_date.strftime('%Y%m%d')
        
        search_query = f"cat:{'+OR+cat:'.join(categories)}+AND+submittedDate:[{date_str}*+TO+*]"
        
        papers = []
        async with aiohttp.ClientSession() as session:
            batch_size = 100
            start = 0
            
            while True:
                print(f"Fetching papers {start}-{start+batch_size-1}...")
                xml_content = await self.query_arxiv(session, search_query, start, batch_size)
                batch_papers = self.parse_arxiv_response(xml_content)
                
                if not batch_papers:
                    break
                    
                papers.extend(batch_papers)
                start += batch_size
                
                # Stop after reasonable number for initial testing
                if len(papers) >= 1000:
                    break
                    
        return papers
    
    def generate_cypher(self, papers, output_file='papers_batch.cypher'):
        """Generate Neo4j Cypher statements for paper data."""
        output_path = Path(output_file)
        
        with open(output_path, 'w') as f:
            # Create uniqueness constraints first
            f.write("// Constraints\n")
            f.write("CREATE CONSTRAINT paper_arxiv_id IF NOT EXISTS FOR (p:Paper) REQUIRE p.arxiv_id IS UNIQUE;\n")
            f.write("CREATE CONSTRAINT author_name IF NOT EXISTS FOR (a:Author) REQUIRE a.name IS UNIQUE;\n\n")
            
            # Generate MERGE statements for papers and authors
            f.write("// Papers and Authors\n")
            for paper in papers:
                # Escape quotes in strings
                title = paper['title'].replace('"', '\\"')
                abstract = paper['abstract'].replace('"', '\\"')
                
                f.write(f'MERGE (p:Paper {{arxiv_id: "{paper["arxiv_id"]}"}})\n')
                f.write(f'ON CREATE SET p.title = "{title}", ')
                f.write(f'p.abstract = "{abstract}", ')
                f.write(f'p.submitted = "{paper["submitted"]}", ')
                f.write(f'p.categories = {json.dumps(paper["categories"])}, ')
                f.write(f'p.source = "arxiv";\n\n')
                
                # Create author relationships
                for author_name in paper['authors']:
                    escaped_name = author_name.replace('"', '\\"')
                    f.write(f'MERGE (a:Author {{name: "{escaped_name}"}});\n')
                    f.write(f'MATCH (p:Paper {{arxiv_id: "{paper["arxiv_id"]}"}}), ')
                    f.write(f'(a:Author {{name: "{escaped_name}"}}) ')
                    f.write(f'MERGE (p)-[:AUTHORED_BY]->(a);\n')
                
                f.write("\n")
        
        print(f"Generated {len(papers)} papers in {output_path}")

async def main():
    scraper = ArxivScraper()
    print("Fetching recent AI papers from ArXiv...")
    
    papers = await scraper.fetch_papers()
    print(f"Retrieved {len(papers)} papers")
    
    scraper.generate_cypher(papers, 'output/papers_initial.cypher')
    print("Cypher file ready for Neo4j import")

if __name__ == "__main__":
    asyncio.run(main())