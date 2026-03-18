
##  Load librairy         ############################################################
######################################################################################
import os, gzip
import glob, shutil

import random, string
import argparse

##  Import arguments         ############################################################
######################################################################################

parser = argparse.ArgumentParser()
parser.add_argument("--max_ratio", required=True, type=int,
                        help="max ratio of contamination (between 1 and 99)")
parser.add_argument("--min_ratio", required=True, type=int)
parser.add_argument("--replicat", required=True, type=int)

args = parser.parse_args()


##  Define functions      ############################################################
######################################################################################
def randomword(length):
  letters = string.ascii_lowercase
  return ''.join(random.choice(letters) for i in range(length))
  
def count_lines(f):
    line_count = 0
    with gzip.open(f, 'rt') as f:
        for _ in f:
            line_count += 1
    return line_count

######################################################################################
######################################################################################

p_ = "simulation/raw/"
o_ = "simulation/contamination/"
fastq_ = glob.glob(p_+"*100X_R1.fastq.gz")
print(fastq_)
print('')
print('')

if not os.path.isdir(o_):
    os.makedirs(o_)

with open('contamination.log', 'w') as log:
    for in_fastq in fastq_:
        R1 = in_fastq
        R2 = in_fastq.replace("_R1.fastq.gz", "_R2.fastq.gz")
            
        contamination_pool = fastq_.copy()
        contamination_pool.remove(in_fastq)
        print(contamination_pool)
        print('')
        print('')
        
        for conta_fastq in contamination_pool:
            
            for y in range(args.replicat):
                R1_conta = random.choice(contamination_pool)
                R2_conta = R1_conta.replace("_R1.fastq.gz", "_R2.fastq.gz")

                    
                n = count_lines(R1)
                pct_conta = random.randint(args.min_ratio, args.max_ratio)
                n_conta = str(int(round(n*pct_conta/100, 0)))
                    
                _ = os.path.basename(R1).split('_')
                __ = os.path.basename(R1_conta).split('_')
                out_name = _[0][0].lower()+_[1][0].lower()+"-"+str(pct_conta)+"-"+__[0][0].lower()+__[1][0].lower()+"_"+randomword(4)+"_R1.fastq"
                
                log_line = [out_name, os.path.basename(R1), os.path.basename(R1_conta), str(n), str(pct_conta), str(n_conta)]
                log.write('\t'.join(log_line)+'\n')
                
                print(">>>>>>>>>> start R1")
                print("    subsample...")
                cmd = "seqkit sample -s 42 -n "+n_conta+" "+R1_conta+" > tmp_R1.fq"
                os.system(cmd)
                print("    and zip...")
                os.system("gzip -f tmp_R1.fq")
                print("    and merge with raw fastq...")
                cmd = "zcat "+R1+" tmp_R1.fq.gz > tmp_R1.fq"
                os.system(cmd)
                print("    and zip again...")
                os.system("gzip -f tmp_R1.fq")
                print("    and shuffle...")
                cmd = "seqkit shuffle -s 42 tmp_R1.fq.gz > "+o_+out_name
                os.system(cmd)
                print("    and final zip!!")
                os.system("gzip -f "+o_+out_name)
                
                print(">>>>>>>>>> start R2")
                print("    subsample...")
                cmd = "seqkit sample -s 42 -n "+n_conta+" "+R2_conta+" > tmp_R2.fq"
                os.system(cmd)
                print("    and zip...")
                os.system("gzip -f tmp_R2.fq")
                print("    and merge with raw fastq...")
                cmd = "zcat "+R2+" tmp_R2.fq.gz > tmp_R2.fq"
                os.system(cmd)
                print("    and zip again...")
                os.system("gzip -f tmp_R2.fq")
                print("    and shuffle...")
                cmd = "seqkit shuffle -s 42 tmp_R2.fq.gz > "+o_+out_name.replace("_R1.fastq", "_R2.fastq")
                os.system(cmd)
                print("    and final zip!!")
                os.system("gzip -f "+o_+out_name.replace("_R1.fastq", "_R2.fastq"))

