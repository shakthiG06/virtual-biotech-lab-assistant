"""
Management command to populate the database with sample biotechnology learning content.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from learning.models import Category, Module, Lesson, LearningPath, LearningPathModule
from assessments.models import Quiz, Question, Answer
from analytics.models import Achievement


# Difficulty mapping
DIFFICULTY_MAP = {
    'beginner': 1,
    'intermediate': 2,
    'advanced': 3,
    'expert': 4
}


class Command(BaseCommand):
    help = 'Populate database with sample biotechnology learning content'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create Categories
        categories_data = [
            {
                'name': 'Molecular Biology',
                'description': 'Study of biological molecules and their interactions',
                'icon': 'fa-dna',
                'color': '#10b981'
            },
            {
                'name': 'Genetic Engineering',
                'description': 'Techniques for manipulating genetic material',
                'icon': 'fa-scissors',
                'color': '#3b82f6'
            },
            {
                'name': 'Cell Biology',
                'description': 'Structure and function of cells',
                'icon': 'fa-circle-nodes',
                'color': '#8b5cf6'
            },
            {
                'name': 'Bioinformatics',
                'description': 'Computational analysis of biological data',
                'icon': 'fa-computer',
                'color': '#f59e0b'
            },
            {
                'name': 'Protein Engineering',
                'description': 'Design and modification of proteins',
                'icon': 'fa-cubes',
                'color': '#ef4444'
            },
            {
                'name': 'Microbiology',
                'description': 'Study of microorganisms and their applications',
                'icon': 'fa-bacterium',
                'color': '#06b6d4'
            },
        ]
        
        categories = {}
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'slug': slugify(cat_data['name']),
                    'description': cat_data['description'],
                    'icon': cat_data['icon'],
                    'color': cat_data['color']
                }
            )
            categories[cat_data['name']] = cat
            if created:
                self.stdout.write(f'  Created category: {cat.name}')
        
        # Create Modules with Lessons
        modules_data = [
            {
                'title': 'Introduction to DNA Structure',
                'category': 'Molecular Biology',
                'description': 'Learn about the fundamental structure of DNA, including the double helix, base pairing, and the central dogma of molecular biology.',
                'difficulty': 'beginner',
                'duration': 45,
                'lessons': [
                    {
                        'title': 'The Discovery of DNA',
                        'content': '''# The Discovery of DNA

## Historical Background

The story of DNA's discovery is one of science's most fascinating tales, spanning decades and involving many brilliant minds.

### Key Contributors

**Friedrich Miescher (1869)**
- First isolated DNA from white blood cells
- Called it "nuclein"
- Discovered the substance was rich in phosphorus

**Erwin Chargaff (1950)**
- Discovered base pairing rules
- Adenine = Thymine (A=T)
- Guanine = Cytosine (G=C)

**Watson and Crick (1953)**
- Proposed the double helix structure
- Built on X-ray diffraction data from Rosalind Franklin
- Won Nobel Prize in 1962

## The Double Helix Model

The DNA double helix has these key features:
- Two antiparallel strands
- Sugar-phosphate backbone on the outside
- Nitrogenous bases on the inside
- Hydrogen bonds between complementary bases

### Base Pairing Rules

| Base | Pairs With | Bonds |
|------|------------|-------|
| Adenine (A) | Thymine (T) | 2 H-bonds |
| Guanine (G) | Cytosine (C) | 3 H-bonds |

## Why This Matters

Understanding DNA structure is fundamental to:
- Gene therapy
- Forensic science
- Personalized medicine
- Evolutionary biology
''',
                        'order': 1,
                        'duration': 15
                    },
                    {
                        'title': 'DNA Replication',
                        'content': '''# DNA Replication

## Overview

DNA replication is the process by which DNA makes a copy of itself during cell division. This is a semi-conservative process.

## Key Enzymes

### 1. Helicase
- Unwinds the double helix
- Breaks hydrogen bonds between bases
- Creates the replication fork

### 2. Primase
- Synthesizes RNA primers
- Provides a starting point for DNA polymerase

### 3. DNA Polymerase III
- Main replication enzyme
- Adds nucleotides in 5' to 3' direction
- Has proofreading capability

### 4. DNA Polymerase I
- Removes RNA primers
- Replaces with DNA nucleotides

### 5. Ligase
- Joins Okazaki fragments
- Seals sugar-phosphate backbone

## Leading vs Lagging Strand

**Leading Strand:**
- Synthesized continuously
- Follows the replication fork

**Lagging Strand:**
- Synthesized in fragments (Okazaki fragments)
- Requires multiple primers

## Practice Question

What is the role of DNA ligase in replication?
''',
                        'order': 2,
                        'duration': 20
                    },
                    {
                        'title': 'DNA Mutations and Repair',
                        'content': '''# DNA Mutations and Repair

## Types of Mutations

### Point Mutations

**Substitution:**
- Transition: purine ↔ purine, pyrimidine ↔ pyrimidine
- Transversion: purine ↔ pyrimidine

**Effects:**
- Silent: No amino acid change
- Missense: Different amino acid
- Nonsense: Creates stop codon

### Frameshift Mutations
- Insertions: Adding base(s)
- Deletions: Removing base(s)
- Shifts reading frame, usually devastating

## DNA Repair Mechanisms

### 1. Mismatch Repair
- Corrects replication errors
- Recognizes mismatched bases
- Removes and replaces incorrect nucleotides

### 2. Base Excision Repair
- Fixes single damaged bases
- DNA glycosylase removes damaged base
- Creates AP site for repair

### 3. Nucleotide Excision Repair
- Removes bulky lesions (e.g., thymine dimers)
- Cuts out damaged segment
- DNA polymerase fills gap

## Clinical Significance

Defects in repair mechanisms cause:
- Xeroderma pigmentosum (NER defect)
- Lynch syndrome (MMR defect)
- Various cancers
''',
                        'order': 3,
                        'duration': 10
                    }
                ]
            },
            {
                'title': 'CRISPR-Cas9 Gene Editing',
                'category': 'Genetic Engineering',
                'description': 'Master the revolutionary CRISPR-Cas9 technology for precise genome editing, including design principles and applications.',
                'difficulty': 'intermediate',
                'duration': 90,
                'lessons': [
                    {
                        'title': 'Introduction to CRISPR',
                        'content': '''# Introduction to CRISPR

## What is CRISPR?

CRISPR (Clustered Regularly Interspaced Short Palindromic Repeats) is a revolutionary gene-editing technology that allows scientists to edit DNA with unprecedented precision.

## Discovery and Origin

### Natural Function
- Part of bacterial immune system
- Protects against viral infections
- Stores "memories" of past infections

### Nobel Prize (2020)
Jennifer Doudna and Emmanuelle Charpentier won the Nobel Prize in Chemistry for developing CRISPR-Cas9 as a genome editing tool.

## Components of CRISPR-Cas9

### 1. Guide RNA (gRNA)
- 20 nucleotide sequence
- Complementary to target DNA
- Directs Cas9 to correct location

### 2. Cas9 Protein
- Molecular scissors
- Creates double-strand breaks
- Requires PAM sequence (NGG)

## How It Works

1. **Design**: Create gRNA matching target gene
2. **Delivery**: Introduce CRISPR components into cell
3. **Binding**: gRNA guides Cas9 to target
4. **Cutting**: Cas9 creates double-strand break
5. **Repair**: Cell repairs DNA (NHEJ or HDR)
''',
                        'order': 1,
                        'duration': 20
                    },
                    {
                        'title': 'Designing Guide RNAs',
                        'content': '''# Designing Guide RNAs

## gRNA Structure

### Spacer Sequence (20 nt)
- Targets specific DNA sequence
- Must be adjacent to PAM
- Determines specificity

### Scaffold Sequence
- Constant region
- Binds to Cas9 protein
- Essential for function

## Design Considerations

### 1. PAM Sequence
```
Target:  5'-NNNNNNNNNNNNNNNNNNNNN-NGG-3'
         |_____________________|  |__|
              Target site       PAM
```
- Cas9 requires NGG PAM
- Located 3' of target sequence
- Cannot edit without PAM

### 2. Off-Target Effects
- Minimize similar sequences in genome
- Use bioinformatics tools
- Consider mismatches tolerance

### 3. GC Content
- Optimal: 40-70%
- Affects binding stability
- Influences cutting efficiency

## Online Tools

| Tool | URL | Features |
|------|-----|----------|
| Benchling | benchling.com | gRNA design, off-target analysis |
| CRISPOR | crispor.tefor.net | Scoring, efficiency prediction |
| Cas-OFFinder | rgenome.net | Off-target finder |

## Best Practices

1. Design multiple gRNAs per target
2. Test efficiency experimentally
3. Validate with sequencing
4. Consider delivery method
''',
                        'order': 2,
                        'duration': 25
                    },
                    {
                        'title': 'CRISPR Applications',
                        'content': '''# CRISPR Applications

## Therapeutic Applications

### Gene Therapy
- **Sickle Cell Disease**: Editing BCL11A gene
- **CAR-T Therapy**: Engineering immune cells
- **Muscular Dystrophy**: Correcting dystrophin gene

### Ongoing Clinical Trials
- Beta-thalassemia
- HIV (CCR5 knockout)
- Various cancers

## Agricultural Applications

### Crop Improvement
- Disease resistance
- Drought tolerance
- Improved nutrition
- Higher yields

### Examples
- Non-browning mushrooms
- High-oleic soybeans
- Hornless cattle

## Research Applications

### Gene Function Studies
- Knockout screens
- Gene activation/inhibition
- Functional genomics

### Disease Modeling
- Create disease models
- Study genetic conditions
- Test therapeutics

## Ethical Considerations

### Concerns
- Germline editing
- Off-target effects
- Accessibility and equity
- Environmental impact

### Regulations
- FDA oversight for therapeutics
- USDA for agricultural apps
- International guidelines
''',
                        'order': 3,
                        'duration': 20
                    },
                    {
                        'title': 'Advanced CRISPR Techniques',
                        'content': '''# Advanced CRISPR Techniques

## Beyond Traditional Cas9

### 1. Base Editing
- No double-strand breaks
- Direct conversion of bases
- C→T (CBE) or A→G (ABE)
- Reduced off-target editing

### 2. Prime Editing
- "Search and replace" approach
- Can make any small edit
- Uses modified Cas9 (nickase)
- pegRNA provides template

### 3. CRISPRa (Activation)
- Dead Cas9 (dCas9)
- Fused to activator domain
- Turns genes ON
- No DNA cutting

### 4. CRISPRi (Inhibition)
- Dead Cas9 (dCas9)
- Blocks transcription
- Turns genes OFF
- Reversible

## Alternative Cas Proteins

| Protein | PAM | Size | Notes |
|---------|-----|------|-------|
| SpCas9 | NGG | 4.2kb | Most common |
| SaCas9 | NNGRRT | 3.2kb | Smaller, AAV compatible |
| Cas12a | TTTV | 3.9kb | Sticky ends |
| Cas13 | None | Varies | Targets RNA |

## Delivery Methods

### Viral Vectors
- AAV (in vivo)
- Lentivirus (ex vivo)
- Size limitations

### Non-Viral Methods
- Lipid nanoparticles
- Electroporation
- Microinjection

## Future Directions

- Improved specificity
- In vivo delivery
- Multi-gene editing
- Epigenetic editing
''',
                        'order': 4,
                        'duration': 25
                    }
                ]
            },
            {
                'title': 'PCR Fundamentals',
                'category': 'Molecular Biology',
                'description': 'Learn the principles and applications of Polymerase Chain Reaction (PCR), one of the most important techniques in molecular biology.',
                'difficulty': 'beginner',
                'duration': 60,
                'lessons': [
                    {
                        'title': 'PCR Basics',
                        'content': '''# PCR Basics

## What is PCR?

Polymerase Chain Reaction (PCR) is a technique to amplify specific DNA sequences exponentially.

## Invented by Kary Mullis (1983)
- Won Nobel Prize in Chemistry (1993)
- Revolutionary for molecular biology

## PCR Components

### 1. Template DNA
- The DNA containing your target sequence
- Can be genomic DNA, plasmid, cDNA

### 2. Primers
- Short oligonucleotides (18-25 bp)
- Forward and reverse primers
- Flank the target region

### 3. DNA Polymerase
- Taq polymerase (most common)
- Heat-stable (from Thermus aquaticus)
- Works at 72°C

### 4. dNTPs
- Building blocks (dATP, dTTP, dGTP, dCTP)
- Used to synthesize new DNA

### 5. Buffer & Mg²⁺
- Optimal pH for enzyme
- Mg²⁺ is cofactor for polymerase

## The PCR Cycle

| Step | Temperature | Time | Purpose |
|------|-------------|------|---------|
| Denaturation | 94-98°C | 30s | Separate strands |
| Annealing | 50-65°C | 30s | Primers bind |
| Extension | 72°C | 1min/kb | DNA synthesis |

## Exponential Amplification

After n cycles: 2^n copies
- 20 cycles → ~1 million copies
- 30 cycles → ~1 billion copies
''',
                        'order': 1,
                        'duration': 20
                    },
                    {
                        'title': 'PCR Applications',
                        'content': '''# PCR Applications

## Diagnostic Applications

### Infectious Disease Detection
- COVID-19 (RT-qPCR)
- HIV viral load
- Tuberculosis
- Hepatitis viruses

### Genetic Testing
- Inherited diseases
- Carrier screening
- Prenatal diagnosis

## Research Applications

### Cloning
- Amplify genes for cloning
- Add restriction sites via primers
- Generate templates

### Sequencing
- Sanger sequencing templates
- Next-generation sequencing libraries
- Targeted amplification

### Mutagenesis
- Site-directed mutagenesis
- Insertion/deletion
- Domain swapping

## Forensic Science

### DNA Fingerprinting
- Crime scene analysis
- Paternity testing
- Identification of remains

### Requirements
- Works with minute samples
- Can analyze degraded DNA
- Highly specific

## Variations of PCR

| Technique | Application |
|-----------|-------------|
| RT-PCR | RNA detection |
| qPCR | Quantification |
| Multiplex PCR | Multiple targets |
| Nested PCR | Increased specificity |
| Touchdown PCR | Reduce non-specific amplification |
''',
                        'order': 2,
                        'duration': 20
                    },
                    {
                        'title': 'Troubleshooting PCR',
                        'content': '''# Troubleshooting PCR

## Common Problems & Solutions

### No Product

**Possible Causes:**
- Primers not annealing
- Template degraded
- Wrong Mg²⁺ concentration

**Solutions:**
- Lower annealing temperature
- Use fresh template
- Titrate Mg²⁺ (1.5-4.0 mM)

### Multiple Bands

**Possible Causes:**
- Non-specific primer binding
- Annealing temperature too low
- Too many cycles

**Solutions:**
- Increase annealing temperature
- Use touchdown PCR
- Reduce cycle number (25-30)

### Smeared Products

**Possible Causes:**
- Degraded DNA
- Extension time too short
- Too much template

**Solutions:**
- Use fresh template
- Increase extension time
- Dilute template (1-10 ng)

## Primer Design Tips

### Guidelines
1. Length: 18-25 nucleotides
2. GC content: 40-60%
3. Tm: 55-65°C
4. Avoid self-complementarity
5. 3' end should be G or C

### Tm Calculation
Simple formula: Tm = 4(G+C) + 2(A+T)

## Controls

### Positive Control
- Known template that works
- Confirms reagents are functional

### Negative Control
- No template (water)
- Detects contamination

### Internal Control
- Separate target in same reaction
- Controls for inhibitors
''',
                        'order': 3,
                        'duration': 20
                    }
                ]
            },
            {
                'title': 'Protein Structure and Function',
                'category': 'Protein Engineering',
                'description': 'Understand the hierarchical organization of protein structure and how structure determines function.',
                'difficulty': 'intermediate',
                'duration': 75,
                'lessons': [
                    {
                        'title': 'Levels of Protein Structure',
                        'content': '''# Levels of Protein Structure

## Overview

Proteins have four levels of structural organization, each building upon the previous level.

## Primary Structure

### Definition
- Linear sequence of amino acids
- Connected by peptide bonds
- Determined by gene sequence

### Importance
- Dictates all higher-order structure
- Mutations here affect function
- Used for protein identification

## Secondary Structure

### α-Helix
- Right-handed coil
- 3.6 residues per turn
- Hydrogen bonds: C=O to N-H (i to i+4)
- Common in membrane proteins

### β-Sheet
- Extended strands
- Parallel or antiparallel
- H-bonds between strands
- Forms pleated sheet

### Other Structures
- β-turns (reverse direction)
- 310 helix (tighter)
- Random coil (no regular structure)

## Tertiary Structure

### Definition
3D arrangement of all atoms in a single polypeptide chain

### Stabilizing Forces
- Hydrogen bonds
- Ionic interactions
- Hydrophobic interactions
- Disulfide bridges
- Van der Waals forces

### Domains
- Independent folding units
- Often have distinct functions
- Can be modular and swapped

## Quaternary Structure

### Definition
- Arrangement of multiple polypeptide subunits
- Not all proteins have it

### Examples
- Hemoglobin (α2β2)
- Antibodies (2 heavy + 2 light chains)
- Multi-enzyme complexes
''',
                        'order': 1,
                        'duration': 25
                    },
                    {
                        'title': 'Protein Folding',
                        'content': '''# Protein Folding

## The Folding Problem

How does a linear amino acid sequence fold into a specific 3D structure?

### Levinthal's Paradox
- Astronomical number of possible conformations
- Random sampling would take longer than age of universe
- Yet proteins fold in milliseconds to seconds

## Folding Process

### 1. Hydrophobic Collapse
- Non-polar residues cluster inside
- Reduces exposure to water
- Drives initial folding

### 2. Secondary Structure Formation
- Local interactions form α-helices and β-sheets
- Rapid process

### 3. Tertiary Structure
- Long-range interactions
- Fine-tuning of structure

### Energy Landscape
- Funnel-shaped
- Native state at minimum
- Multiple pathways to fold

## Chaperones

### Molecular Chaperones
- Assist in protein folding
- Prevent aggregation
- Do not become part of final structure

### Types
| Chaperone | Function |
|-----------|----------|
| Hsp70 | Binds unfolded proteins |
| Hsp60 (GroEL/ES) | Folding chamber |
| Hsp90 | Maturation of signaling proteins |

## Misfolding Diseases

### Prion Diseases
- Mad cow disease, CJD
- Misfolded PrP protein

### Amyloid Diseases
- Alzheimer's (Aβ plaques)
- Parkinson's (α-synuclein)
- Type 2 Diabetes (IAPP)

### Cystic Fibrosis
- CFTR misfolding
- ΔF508 mutation
''',
                        'order': 2,
                        'duration': 25
                    },
                    {
                        'title': 'Structure-Function Relationships',
                        'content': '''# Structure-Function Relationships

## How Structure Determines Function

### Active Sites
- Specific 3D pocket
- Binding specificity
- Catalytic residues positioned precisely

### Binding Sites
- Shape complementarity
- Chemical complementarity
- Induced fit

## Examples of Structure-Function

### Hemoglobin
**Structure:**
- Tetramer (α2β2)
- Each subunit has heme group
- Cooperative binding

**Function:**
- Oxygen transport
- Allosteric regulation
- Bohr effect for O2 release

### Antibodies

**Structure:**
- Y-shaped molecule
- Variable regions (Fab)
- Constant regions (Fc)

**Function:**
- Antigen recognition
- Effector functions
- Diverse repertoire

## Enzyme Catalysis

### Lock and Key Model
- Rigid active site
- Exact complementarity

### Induced Fit Model (modern)
- Flexible active site
- Conformational change upon binding
- Better explains catalysis

## Allosteric Regulation

### Definition
Binding at one site affects activity at another

### Types
- Positive effectors (activators)
- Negative effectors (inhibitors)

### Mechanism
- Conformational changes
- Shifts between R and T states
- Cooperativity in multi-subunit proteins

## Implications for Drug Design

- Target active sites
- Target allosteric sites
- Structure-based drug design
- Consider protein dynamics
''',
                        'order': 3,
                        'duration': 25
                    }
                ]
            },
            {
                'title': 'Introduction to Bioinformatics',
                'category': 'Bioinformatics',
                'description': 'Learn the fundamentals of computational biology, including sequence analysis, databases, and basic algorithms.',
                'difficulty': 'beginner',
                'duration': 60,
                'lessons': [
                    {
                        'title': 'Biological Databases',
                        'content': '''# Biological Databases

## Why Databases Matter

Bioinformatics relies on vast amounts of biological data stored in specialized databases.

## Major Sequence Databases

### GenBank/NCBI
- Comprehensive nucleotide database
- Contains >200 million sequences
- Free and publicly accessible
- Updated daily

### UniProt
**Swiss-Prot:**
- Manually curated
- High-quality annotations
- ~500,000 entries

**TrEMBL:**
- Automatically annotated
- Larger but less reliable
- ~200 million entries

### Ensembl
- Genome browser
- Gene annotations
- Comparative genomics

## Structure Databases

### PDB (Protein Data Bank)
- 3D structural data
- X-ray, NMR, Cryo-EM structures
- >200,000 structures
- Essential for drug design

### AlphaFold Database
- Predicted structures
- Covers most known proteins
- Revolutionary accuracy

## Accessing Databases

### Web Interfaces
- NCBI website
- UniProt website
- Direct search and download

### Programmatic Access
- APIs
- Command-line tools
- BioPython, BioPerl

## Best Practices

1. Use appropriate database for your needs
2. Check version and release date
3. Cite databases in publications
4. Download from official sources
''',
                        'order': 1,
                        'duration': 20
                    },
                    {
                        'title': 'Sequence Alignment',
                        'content': '''# Sequence Alignment

## Purpose of Alignment

Compare sequences to find:
- Evolutionary relationships
- Functional similarities
- Conserved regions

## Types of Alignment

### Pairwise Alignment

**Global (Needleman-Wunsch)**
- Aligns entire length of both sequences
- Best for similar-length sequences
- Finds optimal alignment end-to-end

**Local (Smith-Waterman)**
- Finds best matching region
- Good for finding domains
- Ignores poorly matching regions

### Multiple Sequence Alignment
- Aligns 3+ sequences
- Tools: ClustalW, MUSCLE, T-Coffee
- Used for phylogenetics

## Scoring Systems

### Identity
- Simple match/mismatch
- +1 for match, -1 for mismatch

### Substitution Matrices

**PAM Matrices:**
- Based on evolution
- PAM250 for distant sequences

**BLOSUM Matrices:**
- Based on observed substitutions
- BLOSUM62 most common default

### Gap Penalties
- Gap opening: Large penalty
- Gap extension: Smaller penalty
- Prevents excessive gaps

## BLAST

### Basic Local Alignment Search Tool
- Most widely used tool
- Heuristic (fast but not exact)
- Various versions:

| Program | Query | Database |
|---------|-------|----------|
| blastn | Nucleotide | Nucleotide |
| blastp | Protein | Protein |
| blastx | Nucleotide | Protein |
| tblastn | Protein | Nucleotide |

### E-value
- Expected number of random matches
- Lower = more significant
- <10^-5 typically significant
''',
                        'order': 2,
                        'duration': 25
                    },
                    {
                        'title': 'Basic Bioinformatics Tools',
                        'content': '''# Basic Bioinformatics Tools

## Online Tools

### NCBI Tools
- **BLAST**: Sequence similarity search
- **ORF Finder**: Find open reading frames
- **Primer-BLAST**: Design PCR primers

### ExPASy Tools
- **Translate**: DNA to protein
- **ProtParam**: Protein parameters
- **PROSITE**: Domain search

### Alignment Tools
- **Clustal Omega**: Multiple alignment
- **T-Coffee**: Multiple alignment
- **EMBOSS**: Suite of tools

## File Formats

### FASTA
```
>sequence_name description
ATGCGATCGATCGATCGATC
GATCGATCGATCGATCGATC
```

### GenBank
- Annotated sequences
- Feature tables
- Cross-references

### PDB
- 3D coordinates
- Atom positions
- Experimental details

## Python for Bioinformatics

### BioPython
```python
from Bio import SeqIO
from Bio.Seq import Seq

# Read sequences
for record in SeqIO.parse("file.fasta", "fasta"):
    print(record.id)
    print(str(record.seq))

# Translate
coding_seq = Seq("ATGGCCATTGTAATGGGCCGCTG")
protein = coding_seq.translate()
```

## Common Tasks

### 1. Sequence Retrieval
- Download from databases
- Parse different formats

### 2. Sequence Analysis
- GC content
- ORF finding
- Motif search

### 3. Phylogenetics
- Build trees
- Analyze evolution
- Compare species
''',
                        'order': 3,
                        'duration': 15
                    }
                ]
            },
            {
                'title': 'Cell Culture Techniques',
                'category': 'Cell Biology',
                'description': 'Learn essential techniques for growing and maintaining mammalian cell cultures in the laboratory.',
                'difficulty': 'beginner',
                'duration': 50,
                'lessons': [
                    {
                        'title': 'Cell Culture Basics',
                        'content': '''# Cell Culture Basics

## What is Cell Culture?

Growing cells outside their natural environment in controlled laboratory conditions.

## Types of Cell Cultures

### Primary Cells
- Directly from tissue
- Limited lifespan
- More physiologically relevant

### Cell Lines
- Immortalized cells
- Unlimited growth potential
- May have altered characteristics

### Common Cell Lines
| Line | Origin | Use |
|------|--------|-----|
| HeLa | Cervical cancer | General research |
| HEK293 | Embryonic kidney | Protein production |
| CHO | Hamster ovary | Biopharmaceuticals |
| NIH 3T3 | Mouse fibroblast | Transformation studies |

## Growth Requirements

### Culture Medium
- Nutrients (glucose, amino acids)
- Salts and buffers
- pH indicator (phenol red)

### Serum (usually FBS)
- Growth factors
- Hormones
- Attachment factors

### Conditions
- 37°C incubator
- 5% CO2
- Humidified atmosphere

## Aseptic Technique

### Critical Steps
1. Work in laminar flow hood
2. Sterilize all surfaces
3. Never leave containers open
4. Use sterile pipettes
5. Spray hands with 70% ethanol

## Basic Equipment

- Biosafety cabinet
- CO2 incubator
- Inverted microscope
- Centrifuge
- Water bath
''',
                        'order': 1,
                        'duration': 15
                    },
                    {
                        'title': 'Subculturing and Maintenance',
                        'content': '''# Subculturing and Maintenance

## Why Subculture?

- Cells reach confluency
- Nutrients depleted
- Waste products accumulate
- Maintain healthy culture

## Subculturing Procedure

### 1. Assess Cells
- Check confluence (70-80% ideal)
- Observe morphology
- Check for contamination

### 2. Remove Medium
- Aspirate spent medium
- Be careful not to disturb cells

### 3. Wash
- Add PBS or HBSS
- Remove serum proteins
- Aspirate wash

### 4. Trypsinize
- Add trypsin-EDTA
- Incubate 2-5 minutes at 37°C
- Watch under microscope

### 5. Neutralize
- Add serum-containing medium
- Inhibits trypsin activity

### 6. Transfer
- Count cells if needed
- Dilute to appropriate density
- Add to new flask

## Feeding Schedule

| Cell Type | Feeding Frequency |
|-----------|-------------------|
| Fast-growing | Every 1-2 days |
| Slow-growing | Every 2-3 days |
| Suspension | As needed |

## Cell Counting

### Hemocytometer
- Manual counting
- Trypan blue exclusion
- Viability assessment

### Automated Counters
- Faster
- More consistent
- Some measure viability

## Cryopreservation

### Freezing Medium
- 90% FBS + 10% DMSO
- Or commercial freeze medium

### Procedure
1. Harvest cells
2. Resuspend in freeze medium
3. Aliquot to cryovials
4. Slow freeze (-1°C/min)
5. Store in liquid nitrogen
''',
                        'order': 2,
                        'duration': 20
                    },
                    {
                        'title': 'Contamination and Troubleshooting',
                        'content': '''# Contamination and Troubleshooting

## Types of Contamination

### Bacterial
- **Signs:** Turbid medium, pH drop, visible particles
- **Speed:** Rapid (hours)
- **Source:** Environment, reagents

### Fungal
- **Signs:** Fuzzy colonies, hyphal growth
- **Speed:** Moderate (days)
- **Source:** Air, surfaces

### Mycoplasma
- **Signs:** Slow growth, no visible signs
- **Speed:** Slow (weeks)
- **Source:** Other cell lines
- **Detection:** PCR, DAPI staining

## Prevention Strategies

### General Practices
1. Strict aseptic technique
2. Regular hood cleaning
3. Dedicated reagents per cell line
4. Regular mycoplasma testing
5. Quarantine new cell lines

### Medium Preparation
- Filter-sterilize additions
- Store properly
- Check expiration dates

## Troubleshooting Guide

### Slow Growth
- Check serum lot
- Verify CO2 levels
- Check for mycoplasma
- Reduce passage number

### Poor Attachment
- Check trypsin exposure time
- Verify surface coating
- Consider fibronectin coating

### Changed Morphology
- May indicate senescence
- Check for contamination
- Compare to reference images
- Consider fresh stock

### pH Problems
- Check CO2 levels
- Verify bicarbonate in medium
- Check incubator calibration

## When Contamination Occurs

1. **Isolate** the affected culture
2. **Discard** contaminated materials properly
3. **Clean** the hood and incubator
4. **Thaw** new cells from frozen stock
5. **Review** technique and identify source
''',
                        'order': 3,
                        'duration': 15
                    }
                ]
            },
        ]
        
        for mod_data in modules_data:
            category = categories.get(mod_data['category'])
            if not category:
                continue
                
            module, created = Module.objects.get_or_create(
                title=mod_data['title'],
                defaults={
                    'slug': slugify(mod_data['title']),
                    'description': mod_data['description'],
                    'category': category,
                    'difficulty': DIFFICULTY_MAP.get(mod_data['difficulty'], 2),
                    'estimated_duration': mod_data['duration'],
                    'is_published': True
                }
            )
            
            if created:
                self.stdout.write(f'  Created module: {module.title}')
                
                # Create lessons
                for lesson_data in mod_data['lessons']:
                    lesson, _ = Lesson.objects.get_or_create(
                        title=lesson_data['title'],
                        module=module,
                        defaults={
                            'slug': slugify(lesson_data['title']),
                            'content': lesson_data['content'],
                            'order': lesson_data['order'],
                            'estimated_duration': lesson_data['duration']
                        }
                    )
                    self.stdout.write(f'    Created lesson: {lesson.title}')
        
        # Create Quizzes
        self.stdout.write('Creating quizzes...')
        
        quizzes_data = [
            {
                'title': 'DNA Structure Quiz',
                'description': 'Test your knowledge of DNA structure and the central dogma.',
                'category': 'Molecular Biology',
                'difficulty': 'beginner',
                'questions': [
                    {
                        'text': 'What are the three components of a nucleotide?',
                        'type': 'multiple_choice',
                        'explanation': 'A nucleotide consists of a sugar (deoxyribose in DNA), a phosphate group, and a nitrogenous base.',
                        'answers': [
                            {'text': 'Sugar, phosphate group, and nitrogenous base', 'is_correct': True},
                            {'text': 'Amino acid, carboxyl group, and ribose', 'is_correct': False},
                            {'text': 'Lipid, glucose, and nitrogen', 'is_correct': False},
                            {'text': 'Protein, nucleic acid, and carbohydrate', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'Which base pairs with thymine in DNA?',
                        'type': 'multiple_choice',
                        'explanation': 'Adenine pairs with thymine through 2 hydrogen bonds (A=T), while guanine pairs with cytosine through 3 hydrogen bonds (G≡C).',
                        'answers': [
                            {'text': 'Adenine', 'is_correct': True},
                            {'text': 'Guanine', 'is_correct': False},
                            {'text': 'Cytosine', 'is_correct': False},
                            {'text': 'Uracil', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'Who discovered the double helix structure of DNA?',
                        'type': 'multiple_choice',
                        'explanation': 'James Watson and Francis Crick proposed the double helix structure in 1953, building on X-ray crystallography data from Rosalind Franklin.',
                        'answers': [
                            {'text': 'Watson and Crick', 'is_correct': True},
                            {'text': 'Mendel and Darwin', 'is_correct': False},
                            {'text': 'Pasteur and Koch', 'is_correct': False},
                            {'text': 'Leeuwenhoek and Hooke', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'DNA replication is described as semi-conservative because:',
                        'type': 'multiple_choice',
                        'explanation': 'In semi-conservative replication, each new DNA molecule consists of one original (parent) strand and one newly synthesized strand.',
                        'answers': [
                            {'text': 'Each new DNA molecule contains one original and one new strand', 'is_correct': True},
                            {'text': 'The entire DNA molecule is conserved', 'is_correct': False},
                            {'text': 'Only half of the DNA is replicated', 'is_correct': False},
                            {'text': 'The process happens at half the normal speed', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'Which enzyme is responsible for unwinding the DNA double helix during replication?',
                        'type': 'multiple_choice',
                        'explanation': 'Helicase breaks the hydrogen bonds between complementary bases, separating the two strands and creating the replication fork.',
                        'answers': [
                            {'text': 'Helicase', 'is_correct': True},
                            {'text': 'DNA polymerase', 'is_correct': False},
                            {'text': 'Ligase', 'is_correct': False},
                            {'text': 'Primase', 'is_correct': False},
                        ]
                    }
                ]
            },
            {
                'title': 'CRISPR-Cas9 Assessment',
                'description': 'Test your understanding of CRISPR gene editing technology.',
                'category': 'Genetic Engineering',
                'difficulty': 'intermediate',
                'questions': [
                    {
                        'text': 'What does CRISPR stand for?',
                        'type': 'multiple_choice',
                        'explanation': 'CRISPR = Clustered Regularly Interspaced Short Palindromic Repeats, originally discovered as a bacterial immune system.',
                        'answers': [
                            {'text': 'Clustered Regularly Interspaced Short Palindromic Repeats', 'is_correct': True},
                            {'text': 'Complementary RNA Integrated Specific Protein Removal', 'is_correct': False},
                            {'text': 'Cellular Repair of Inserted Specific Protein Regions', 'is_correct': False},
                            {'text': 'Chromatin Restructuring Integrated Sequence Prediction', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'What is the role of the guide RNA (gRNA) in CRISPR-Cas9?',
                        'type': 'multiple_choice',
                        'explanation': 'The guide RNA contains a 20-nucleotide sequence complementary to the target DNA, directing the Cas9 protein to the correct genomic location.',
                        'answers': [
                            {'text': 'Directs Cas9 to the target DNA sequence', 'is_correct': True},
                            {'text': 'Cuts the DNA at random locations', 'is_correct': False},
                            {'text': 'Repairs the DNA after cutting', 'is_correct': False},
                            {'text': 'Prevents Cas9 from working', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'What is the PAM sequence required for SpCas9?',
                        'type': 'multiple_choice',
                        'explanation': 'Streptococcus pyogenes Cas9 (SpCas9) requires an NGG PAM (where N is any nucleotide) immediately 3\' of the target sequence.',
                        'answers': [
                            {'text': 'NGG', 'is_correct': True},
                            {'text': 'NCC', 'is_correct': False},
                            {'text': 'TTTV', 'is_correct': False},
                            {'text': 'NNGRRT', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'Which repair pathway can be used for precise gene insertion?',
                        'type': 'multiple_choice',
                        'explanation': 'Homology-Directed Repair (HDR) uses a template DNA to make precise edits, while NHEJ is error-prone and typically causes insertions or deletions.',
                        'answers': [
                            {'text': 'Homology-Directed Repair (HDR)', 'is_correct': True},
                            {'text': 'Non-Homologous End Joining (NHEJ)', 'is_correct': False},
                            {'text': 'Mismatch Repair (MMR)', 'is_correct': False},
                            {'text': 'Base Excision Repair (BER)', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'What is "base editing" in the context of CRISPR?',
                        'type': 'multiple_choice',
                        'explanation': 'Base editing allows direct conversion of one base to another (e.g., C to T) without creating double-strand breaks, reducing off-target effects.',
                        'answers': [
                            {'text': 'Direct conversion of one DNA base to another without double-strand breaks', 'is_correct': True},
                            {'text': 'Cutting DNA at specific base locations', 'is_correct': False},
                            {'text': 'Adding new bases to the DNA sequence', 'is_correct': False},
                            {'text': 'Removing entire gene segments', 'is_correct': False},
                        ]
                    }
                ]
            },
            {
                'title': 'PCR Fundamentals Quiz',
                'description': 'Test your knowledge of Polymerase Chain Reaction techniques.',
                'category': 'Molecular Biology',
                'difficulty': 'beginner',
                'questions': [
                    {
                        'text': 'Who invented PCR and won the Nobel Prize for it?',
                        'type': 'multiple_choice',
                        'explanation': 'Kary Mullis invented PCR in 1983 and received the Nobel Prize in Chemistry in 1993.',
                        'answers': [
                            {'text': 'Kary Mullis', 'is_correct': True},
                            {'text': 'James Watson', 'is_correct': False},
                            {'text': 'Frederick Sanger', 'is_correct': False},
                            {'text': 'Jennifer Doudna', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'What is the purpose of the denaturation step in PCR?',
                        'type': 'multiple_choice',
                        'explanation': 'The denaturation step (94-98°C) separates the two DNA strands by breaking the hydrogen bonds between complementary bases.',
                        'answers': [
                            {'text': 'Separate the two DNA strands', 'is_correct': True},
                            {'text': 'Allow primers to bind', 'is_correct': False},
                            {'text': 'Extend new DNA strands', 'is_correct': False},
                            {'text': 'Activate the polymerase', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'Why is Taq polymerase commonly used in PCR?',
                        'type': 'multiple_choice',
                        'explanation': 'Taq polymerase, from Thermus aquaticus, is heat-stable and survives the high temperatures needed for denaturation.',
                        'answers': [
                            {'text': 'It is heat-stable and survives denaturation temperatures', 'is_correct': True},
                            {'text': 'It works at room temperature', 'is_correct': False},
                            {'text': 'It is the fastest polymerase available', 'is_correct': False},
                            {'text': 'It has proofreading activity', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'After 20 cycles of PCR, approximately how many copies of the target sequence will there be?',
                        'type': 'multiple_choice',
                        'explanation': 'PCR amplification is exponential: after n cycles, you have approximately 2^n copies. 2^20 ≈ 1 million.',
                        'answers': [
                            {'text': 'About 1 million', 'is_correct': True},
                            {'text': 'About 20', 'is_correct': False},
                            {'text': 'About 200', 'is_correct': False},
                            {'text': 'About 2,000', 'is_correct': False},
                        ]
                    },
                    {
                        'text': 'What is the typical annealing temperature range for PCR primers?',
                        'type': 'multiple_choice',
                        'explanation': 'Primers typically anneal at 50-65°C, depending on their length and GC content. This allows specific binding to the template.',
                        'answers': [
                            {'text': '50-65°C', 'is_correct': True},
                            {'text': '94-98°C', 'is_correct': False},
                            {'text': '72°C', 'is_correct': False},
                            {'text': '37°C', 'is_correct': False},
                        ]
                    }
                ]
            }
        ]
        
        for quiz_data in quizzes_data:
            # Get the DNA Structure module for molecular biology quizzes
            module = None
            if quiz_data['category'] == 'Molecular Biology':
                module = Module.objects.filter(title__icontains='DNA').first()
            elif quiz_data['category'] == 'Genetic Engineering':
                module = Module.objects.filter(title__icontains='CRISPR').first()
            
            quiz, created = Quiz.objects.get_or_create(
                title=quiz_data['title'],
                defaults={
                    'description': quiz_data['description'],
                    'module': module,
                    'passing_score': 70,
                    'time_limit': 15,
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(f'  Created quiz: {quiz.title}')
                
                for i, q_data in enumerate(quiz_data['questions'], 1):
                    question = Question.objects.create(
                        quiz=quiz,
                        question_text=q_data['text'],
                        question_type=q_data['type'],
                        explanation=q_data['explanation'],
                        order=i,
                        points=10
                    )
                    
                    for a_data in q_data['answers']:
                        Answer.objects.create(
                            question=question,
                            answer_text=a_data['text'],
                            is_correct=a_data['is_correct']
                        )
                    
                    self.stdout.write(f'    Created question: {question.question_text[:50]}...')
        
        # Create Achievements
        self.stdout.write('Creating achievements...')
        
        achievements_data = [
            {
                'name': 'First Steps',
                'description': 'Complete your first lesson',
                'icon': 'fa-shoe-prints',
                'category': 'completion',
                'points': 10,
                'criteria': {'lessons_completed': 1}
            },
            {
                'name': 'Curious Mind',
                'description': 'Complete 10 lessons',
                'icon': 'fa-brain',
                'category': 'completion',
                'points': 50,
                'criteria': {'lessons_completed': 10}
            },
            {
                'name': 'Knowledge Seeker',
                'description': 'Complete 25 lessons',
                'icon': 'fa-book-open-reader',
                'category': 'completion',
                'points': 100,
                'criteria': {'lessons_completed': 25}
            },
            {
                'name': 'Quiz Starter',
                'description': 'Complete your first quiz',
                'icon': 'fa-circle-check',
                'category': 'performance',
                'points': 15,
                'criteria': {'quizzes_completed': 1}
            },
            {
                'name': 'Quiz Master',
                'description': 'Score 100% on any quiz',
                'icon': 'fa-crown',
                'category': 'performance',
                'points': 75,
                'criteria': {'perfect_quiz_score': True}
            },
            {
                'name': 'Streak Beginner',
                'description': 'Maintain a 3-day learning streak',
                'icon': 'fa-fire',
                'category': 'streak',
                'points': 25,
                'criteria': {'streak_days': 3}
            },
            {
                'name': 'Streak Champion',
                'description': 'Maintain a 7-day learning streak',
                'icon': 'fa-fire-flame-curved',
                'category': 'streak',
                'points': 100,
                'criteria': {'streak_days': 7}
            },
            {
                'name': 'AI Explorer',
                'description': 'Have 10 conversations with the AI tutor',
                'icon': 'fa-robot',
                'category': 'exploration',
                'points': 30,
                'criteria': {'ai_conversations': 10}
            },
            {
                'name': 'Module Master',
                'description': 'Complete an entire learning module',
                'icon': 'fa-graduation-cap',
                'category': 'completion',
                'points': 50,
                'criteria': {'modules_completed': 1}
            },
            {
                'name': 'Biotech Pioneer',
                'description': 'Complete modules in 3 different categories',
                'icon': 'fa-dna',
                'category': 'exploration',
                'points': 150,
                'criteria': {'categories_explored': 3}
            },
        ]
        
        for ach_data in achievements_data:
            achievement, created = Achievement.objects.get_or_create(
                name=ach_data['name'],
                defaults={
                    'description': ach_data['description'],
                    'icon': ach_data['icon'],
                    'achievement_type': ach_data['category'],
                    'xp_reward': ach_data['points'],
                    'requirements': ach_data['criteria'],
                    'is_active': True
                }
            )
            if created:
                self.stdout.write(f'  Created achievement: {achievement.name}')
        
        # Create Learning Paths
        self.stdout.write('Creating learning paths...')
        
        paths_data = [
            {
                'title': 'Molecular Biology Fundamentals',
                'description': 'Master the core concepts of molecular biology from DNA structure to gene expression.',
                'difficulty': 'beginner',
                'modules': ['Introduction to DNA Structure', 'PCR Fundamentals']
            },
            {
                'title': 'Gene Editing Mastery',
                'description': 'Learn cutting-edge CRISPR technology and its applications in research and medicine.',
                'difficulty': 'intermediate',
                'modules': ['CRISPR-Cas9 Gene Editing']
            },
            {
                'title': 'Computational Biology Starter',
                'description': 'Begin your journey into bioinformatics and computational biology.',
                'difficulty': 'beginner',
                'modules': ['Introduction to Bioinformatics']
            },
        ]
        
        for path_data in paths_data:
            path, created = LearningPath.objects.get_or_create(
                title=path_data['title'],
                defaults={
                    'slug': slugify(path_data['title']),
                    'description': path_data['description'],
                    'difficulty': DIFFICULTY_MAP.get(path_data['difficulty'], 2),
                    'estimated_duration': 5,  # Default 5 hours
                    'is_published': True
                }
            )
            
            if created:
                self.stdout.write(f'  Created learning path: {path.title}')
                
                for i, mod_title in enumerate(path_data['modules'], 1):
                    try:
                        module = Module.objects.get(title=mod_title)
                        LearningPathModule.objects.create(
                            learning_path=path,
                            module=module,
                            order=i
                        )
                    except Module.DoesNotExist:
                        pass
        
        self.stdout.write(self.style.SUCCESS('\nSample data created successfully!'))
        self.stdout.write(self.style.SUCCESS(f'  Categories: {Category.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Modules: {Module.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Lessons: {Lesson.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Quizzes: {Quiz.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Questions: {Question.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Achievements: {Achievement.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Learning Paths: {LearningPath.objects.count()}'))
