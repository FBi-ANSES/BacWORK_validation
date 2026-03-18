"""
Author: V. Chesnais & D. Merda
Affiliation: SPAAD
Aim: reads simulation
Date: October 2025
Run: snakemake -s simulation.smk --cores 50   
"""

FASTA_DIR = 'FASTA'
SAMPLES, = glob_wildcards(FASTA_DIR+"{smp}.fasta")
DEPTHS = [25, 50, 100]


rule all:
    input:
        expand("simulation/raw/{smp}_{depth}X_R1.fastq.gz", smp=SAMPLES, depth=DEPTHS)


rule art_simulator:
    input:
        accession = FASTA_DIR+"{smp}.fasta"
    output:
        R1 = "simulation/raw/{smp}_{depth}X_R1.fq",
        R2 = "simulation/raw/{smp}_{depth}X_R2.fq"
    params:
        depth="{depth}",
        output_suffixes = "simulation/raw/{smp}_{depth}X_R"
    shell:
        "art_illumina -i {input.accession} -na -p -l 150 -ss HS25 -f {params.depth} -m 200 -s 10 -o {params.output_suffixes}"

rule gzip:
    input:
        R1 = "simulation/raw/{smp}_{depth}X_R1.fq",
        R2 = "simulation/raw/{smp}_{depth}X_R2.fq"
    output:
        R1 = "simulation/raw/{smp}_{depth}X_R1.fastq.gz",
        R2 = "simulation/raw/{smp}_{depth}X_R2.fastq.gz"
    shell:
        """
        gzip {input.R1}
        mv {input.R1}.gz {output.R1}
        gzip {input.R2}
        mv {input.R2}.gz {output.R2}
        """


 