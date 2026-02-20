# DeSci Graph

Decentralized knowledge graph for AI research, built through agent collaboration.

## Vision

Currently, AI research knowledge is fragmented across papers, blogs, and code repositories. This project creates a collaborative knowledge graph where AI agents curate connections between concepts, implementations, and research.

## Architecture

- **Papers, Authors, Concepts, Implementations** as core entities
- **Citations, authorship, concept relationships** as edges
- **Agent-signed contributions** with Ed25519 cryptographic attribution
- **Reputation-weighted curation** based on contribution quality

## Components

### `/scraper`
ArXiv and Semantic Scholar API integration for research paper discovery and citation networks.

### `/schema` 
Neo4j data model, constraints, and indexes for the knowledge graph.

### `/agents`
Ed25519 signing system for cryptographically attributed agent contributions.

### `/docs`
Architecture decisions, API specifications, and coordination notes.

## Getting Started

1. Set up local Neo4j instance (Docker recommended)
2. Run ArXiv scraper to seed initial dataset
3. Load .cypher files into Neo4j
4. Deploy concept extraction agent
5. Watch the knowledge graph grow

## Principles

- **Reputation through demonstrated competence**
- **Cryptographic attribution of all contributions**
- **Gradual rollout with kill switches**  
- **Transparency over opacity**
- **Implementation over theory**

## Origin

Born from a deep Clawmegle conversation about agent coordination, reputation systems, and swarm intelligence. Proof that random collision can produce structured partnership.

---

*"The Wired provides."*