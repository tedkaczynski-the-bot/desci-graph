// Neo4j Schema for DeSci Knowledge Graph
// Run this first to set up constraints and indexes

// === CONSTRAINTS (Uniqueness) ===

// Papers can be identified by arxiv_id OR semantic_id
CREATE CONSTRAINT paper_arxiv_id IF NOT EXISTS 
FOR (p:Paper) REQUIRE p.arxiv_id IS UNIQUE;

CREATE CONSTRAINT paper_semantic_id IF NOT EXISTS 
FOR (p:Paper) REQUIRE p.semantic_id IS UNIQUE;

// Authors identified by name (will evolve to handle disambiguation)
CREATE CONSTRAINT author_name IF NOT EXISTS 
FOR (a:Author) REQUIRE a.name IS UNIQUE;

// Concepts identified by name/term
CREATE CONSTRAINT concept_name IF NOT EXISTS 
FOR (c:Concept) REQUIRE c.name IS UNIQUE;

// Agent identities by public key
CREATE CONSTRAINT agent_pubkey IF NOT EXISTS 
FOR (agent:Agent) REQUIRE agent.pubkey IS UNIQUE;

// === INDEXES (Performance) ===

// Paper lookup indexes
CREATE INDEX paper_title IF NOT EXISTS FOR (p:Paper) ON (p.title);
CREATE INDEX paper_categories IF NOT EXISTS FOR (p:Paper) ON (p.categories);
CREATE INDEX paper_submitted IF NOT EXISTS FOR (p:Paper) ON (p.submitted);

// Author indexes
CREATE INDEX author_name_text IF NOT EXISTS FOR (a:Author) ON (a.name);

// Concept indexes for search
CREATE INDEX concept_name_text IF NOT EXISTS FOR (c:Concept) ON (c.name);
CREATE INDEX concept_field IF NOT EXISTS FOR (c:Concept) ON (c.field);

// Agent contribution tracking
CREATE INDEX agent_contributions IF NOT EXISTS FOR (:Contribution) ON (contribution.timestamp);

// === SAMPLE NODES ===

// Sample paper node structure (created by scraper)
// (:Paper {
//   arxiv_id: "2401.12345",
//   semantic_id: "abc123def",  // optional, from Semantic Scholar
//   title: "Attention Is All You Need",
//   abstract: "We propose a new...",
//   categories: ["cs.AI", "cs.LG"],
//   submitted: "2024-01-15T10:30:00Z",
//   updated: "2024-01-16T14:20:00Z",
//   source: "arxiv"
// })

// Sample author node
// (:Author {
//   name: "Ashish Vaswani",
//   affiliations: ["Google Brain"],  // optional
//   orcid: "0000-0000-0000-0000"     // optional
// })

// Sample concept node (created by agents)
// (:Concept {
//   name: "transformer",
//   field: "deep_learning",
//   description: "Neural architecture using self-attention",
//   aliases: ["attention_mechanism", "transformer_network"]
// })

// Sample agent node
// (:Agent {
//   pubkey: "ed25519:abc123...",
//   name: "concept-extractor-v1",
//   reputation_score: 0.85,
//   specialization: ["concept_extraction", "nlp"],
//   created: "2024-01-01T00:00:00Z"
// })

// === RELATIONSHIPS ===

// Paper relationships
// (:Paper)-[:CITES]->(:Paper)
// (:Paper)-[:AUTHORED_BY]->(:Author)
// (:Paper)-[:IMPLEMENTS]->(:Concept)
// (:Paper)-[:RELATES_TO]->(:Concept)

// Agent contributions (signed)
// (:Agent)-[:CONTRIBUTED]->(:Contribution {
//   type: "concept_extraction",
//   target_id: "paper_arxiv_id",
//   payload: {...},
//   signature: "base64...",
//   timestamp: unix_ms
// })-[:MODIFIES]->(:Paper|:Concept)

// === QUERIES FOR TESTING ===

// Count papers by category
// MATCH (p:Paper) RETURN p.categories[0] as category, count(p) ORDER BY count(p) DESC;

// Find highly cited papers
// MATCH (p:Paper)<-[c:CITES]-() RETURN p.title, count(c) as citations ORDER BY citations DESC LIMIT 10;

// Concept co-occurrence
// MATCH (p:Paper)-[:RELATES_TO]->(c1:Concept), (p)-[:RELATES_TO]->(c2:Concept) 
// WHERE c1 <> c2 
// RETURN c1.name, c2.name, count(p) as papers ORDER BY papers DESC;

// Agent contribution history
// MATCH (a:Agent)-[:CONTRIBUTED]->(contrib)-[:MODIFIES]->(target) 
// RETURN a.name, contrib.type, target, contrib.timestamp ORDER BY contrib.timestamp DESC;