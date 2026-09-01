# Project: Automotive Drawing Intelligence Hub (DIH)

## Overview
This project is a specialized AI-driven engineering knowledge system for automotive component drawings. It ingests multi-page PDF and TIFF drawings, reads them with OCR and geometry-aware extraction, understands drawing standards, and builds a persistent, searchable memory of part and drawing context for downstream engineering use.

The goal is to create a digital engineering assistant that behaves like a skilled mechanical design engineer working in a Tier 1 automotive supplier environment, with knowledge of ISO and JASO drawings, GD&T, datum systems, special characteristics, certification requirements, and controlled document templates.

## Project Objective
Create an agentic system that can:
- ingest automotive product-level drawings in PDF/TIFF formats
- perform OCR and structured extraction across 2D views, dimensions, tables, notes, and title blocks
- identify view regions and isolate view crops on demand
- detect and summarize critical dimensions, datum systems, tolerances, and special characteristics
- build a memory graph and project data summary for each drawing
- support template-based outputs in Word, Excel, and PowerPoint using internal controlled-document structure
- expose engineering context in a traceable, auditable way suitable for design review and compliance workflows

## Business Context
Automotive drawing interpretation is a high-skill and high-risk task. Misreading dimensions, tolerances, datum references, or special characteristics can lead to rework, quality escapes, supplier non-compliance, or certification issues. The system is intended to reduce manual interpretation burden while preserving traceability and engineering judgment.

This is not merely a document OCR project. It is a domain-aware engineering extraction and memory platform that understands automotive manufacturing conventions and controlled documentation expectations.

## Target User
- Design engineers
- Quality engineers
- Product engineering teams
- Supplier engineering teams
- Document control / engineering data management users

## Core Functional Goals
1. Read and normalize TIFF/PDF drawing files with high-fidelity preprocessing.
2. Extract all visible text, dimensions, annotations, tables, revision blocks, and identifiers.
3. Understand drawing structure including views, sections, projections, datum planes, and detail callouts.
4. Build a memory map of each drawing with entity and relationship tracking.
5. Flag critical dimensions, statutory/legal requirements, and special characteristics.
6. Produce structured summaries, project folders, and compliance mapping.
7. Generate engineering-ready documents from templates.

## Non-Functional Goals
- High extraction accuracy for technical text and symbols
- Traceability from extracted value to source region
- Explainability for critical flags and compliance conclusions
- Scalability across multiple drawing folders and projects
- Controlled secure handling of proprietary drawing data

## Assumptions
- Source drawings are primarily 2D technical drawings in automotive manufacturing format.
- The project targets engineering knowledge extraction, not an end-to-end CAD-native model rebuild.
- OCR accuracy and view detection will need hybrid analysis combining OCR, computer vision, and rule-based engineering extraction.
- A human-in-the-loop validation layer is required for critical interpretation decisions.

## Scope Statement
In scope:
- PDF/TIFF ingestion
- OCR + text/table extraction
- drawing view detection
- dimension and tolerance extraction
- datum and drawing standard interpretation
- memory graph construction
- template filing and structured export
- critical characteristic flagging

Out of scope for the MVP:
- native 3D CAD model reconstruction from 2D print
- offline fully autonomous certification sign-off
- generic non-engineering document processing

## Key Risks
- OCR errors on dense technical notation and dimension text
- Ambiguity in view interpretation and datums
- Variability across supplier drawing styles and standards
- Legal/special-characteristic definitions depend on customer-specific requirements
- Need for validation with domain experts before production-grade use

## Success Criteria
The system is considered successful when it can process a drawing set, extract engineering-relevant data with high confidence, create a memory map, and produce a summary package that a mechanical design engineer can review without re-reading the entire drawing set manually.
