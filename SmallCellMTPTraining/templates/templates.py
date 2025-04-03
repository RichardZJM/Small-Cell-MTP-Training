# templates.py

qeInputTemplate = """
&control
disk_io = 'none',
prefix = 'diffDFT',
calculation ='scf',
outdir = '{out}',
pseudo_dir = '{pseudopotentialDirectory}',
tstress = .true.
tprnfor = .true.
/
&system
ibrav=0,
nat={nat},
ntyp={ntyp},
ecutwfc={ecut},
ecutrho={erho}
occupations='smearing',
smearing = 'gaussian',
degauss = 0.01,
/
&electrons
mixing_mode='plain',
diagonalization='david',
/
&ions
ion_dynamics = 'bfgs'
/
CELL_PARAMETERS (angstrom)
{ccc}
ATOMIC_SPECIES
{atomic_species}
ATOMIC_POSITIONS (angstrom)
{aaa}
K_POINTS automatic
{k1} {k2} {k3} 0 0 0
"""

qeJobTemplate = """#!/bin/bash
#SBATCH --account=def-hpcg1725
#SBATCH --partition=reserved
#SBATCH --qos=privileged
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task={cpus}
#SBATCH --job-name={jobName}
#SBATCH --output={runFile}
#SBATCH --mem-per-cpu={mem}
#SBATCH --time={time} # time (DD-HH:MM)
#SBATCH --wait

module load    cuda/11.6.1
module load    StdEnv/2020  gcc/9.3.0  openmpi/4.0.3
module load    quantumespresso/6.6

cd {folder}
export OMP_NUM_THREADS={cpus}
mpirun -np 1 pw.x < {inFile} > {outFile}
"""

mdJobTemplate = """#!/bin/bash
#SBATCH --account=def-hpcg1725
#SBATCH --partition=reserved
#SBATCH --qos=privileged
#SBATCH --nodes=1
#SBATCH --ntasks={cpus}
#SBATCH --cpus-per-task=1
#SBATCH --job-name={jobName}
#SBATCH --output={runFile}
#SBATCH --mem-per-cpu={mem}
#SBATCH --time={time} # time (DD-HH:MM)
#SBATCH --wait

module load    cuda/11.6.1
module load       StdEnv/2020  gcc/9.3.0
module load openmpi/4.0.3

cd {folder}
/usr/bin/time -o {timeFile} -f "%e" mpirun -np {cpus} /global/home/hpc5146/interface-lammps-mlip-3/lmp_mpi < {inFile} > {outFile}
"""

mdInputTemplate = """units            metal
dimension        3
boundary         p p p

atom_style       atomic


variable        a       equal  7.42399703
variable        c       equal  1.633

lattice custom {base}                               &
        a1  0.5  -0.8660254038  0.0                &
        a2  0.5   0.8660254038  0.0                &
        a3  0.0   0.0           1.633     &
    basis 0.0  0.0  0.0   &
    basis 0.0  0.0  0.5 &
    basis 0.83333333333 0.66666667  0.25 &
    basis 0.333333333  0.1666666667 0.25 &
    basis  0.83333333333 0.1666666667  0.25 &
    basis 0.1666666667  0.333333333  0.75   &
    basis 0.66666667 0.83333333333 0.75 &
    basis 0.1666666667 0.83333333333  0.75 &
    basis 0.33333333333 0.66666666666  0.0625   &
    basis 0.66666666666  0.333333333333  0.9375    &
    basis 0.66666666666  0.33333333333  0.5625  &
    basis 0.33333333333 0.66666666666  0.4375

# ===== Create simulation box =====
region myregion prism 0 2 0 1 0 1 1.0 0 0 units lattice
create_box 2 myregion

# ===== Assign atom types during atom creation =====
# A atoms (type 2): basis indices 1-4
# B atoms (type 1): basis indices 5-12
create_atoms    1 box                      &
                basis 1 1               &  
                basis 2 1               &  
                basis 3 1               &  
                basis 4 1               &  
                basis 5 1               &  
                basis 6 1               &  
                basis 7 1               &  
                basis 8 1               &  
                basis 9 2               &  
                basis 10 2               &  
                basis 11 2               &  
                basis 12 2               &  


{mass_block}

pair_style mlip      load_from={pot} extrapolation_control=true threshold_save=2.1 threshold_break=10  extrapolation_control:save_extrapolative_to=preselected.cfg
pair_coeff * *

neighbor	0.5 bin
neigh_modify    every 1 delay 5 check yes

timestep	0.001
thermo_style    custom step temp
thermo 1000


fix     1 all npt temp {ttt} {ttt} 0.1 iso {ppp} {ppp} 1

run             30000
"""
# set type 1 type/ratio 2 {conc} 69420


trainJobTemplate = """#!/bin/bash
#SBATCH --account=def-hpcg1725
#SBATCH --partition=reserved
#SBATCH --qos=privileged
#SBATCH --nodes=1
#SBATCH --ntasks={cpus}
#SBATCH --cpus-per-task=1
#SBATCH --job-name={jobName}
#SBATCH --output={runFile}
#SBATCH --mem-per-cpu={mem}
#SBATCH --time={time} # time (DD-HH:MM)
#SBATCH --wait

module load    cuda/11.6.1
module load       StdEnv/2020  gcc/9.3.0
module load openmpi/4.0.3

/usr/bin/time -o {timeFile} -f "%e" mpirun -np {cpus} --oversubscribe  /global/home/hpc5146/mlip-3/bin/mlp train {pot} {train} --init_random={init} --al_mode={mode}
"""
# Alternative with tight tolerance and more iters
# /usr/bin/time -o {timeFile} -f "%e" mpirun -np {cpus} --oversubscribe  /global/home/hpc5146/mlip-3/bin/mlp train {pot} {train} --iteration_limit=10000 --tolerance=0.000001 --init_random={init} --al_mode={mode}

selectJobTemplate = """#!/bin/bash
#SBATCH --account=def-hpcg1725
#SBATCH --partition=reserved
#SBATCH --qos=privileged
#SBATCH --nodes=1
#SBATCH --ntasks={cpus}
#SBATCH --cpus-per-task=1
#SBATCH --job-name={jobName}
#SBATCH --output={runFile}
#SBATCH --mem-per-cpu={mem}
#SBATCH --time={time} # time (DD-HH:MM)
#SBATCH --wait

module load    cuda/11.6.1
module load       StdEnv/2020  gcc/9.3.0
module load openmpi/4.0.3

/usr/bin/time -o {timeFile} -f "%e" mpirun -np {cpus} --oversubscribe  /global/home/hpc5146/mlip-3/bin/mlp select_add {pot} {train} {preselected} {diff}
"""

atomStrainTemplate = """&control
disk_io = 'none',
prefix = 'strainK',
calculation ='scf',
outdir = '{out}',
pseudo_dir = '{pseudo_dir}'
tstress = .true.
tprnfor = .true.
/
&system
ibrav=3,
celldm(1)={cell}
nat=1,
ntyp=1,
ecutwfc=150,
occupations='smearing',
smearing = 'gaussian',
degauss = 0.005,
/
&electrons
mixing_mode='plain',
diagonalization='david',
/
&ions
ion_dynamics = 'bfgs'
/

ATOMIC_SPECIES
K  39.0983 {pseudo}

ATOMIC_POSITIONS (angstrom)
K  0   0   0

K_POINTS automatic
20 20 20 0 0 0
"""

atomShearTemplate = """&control
disk_io = 'none',
prefix = 'shearK',
calculation ='scf',
outdir = '{out}',
pseudo_dir = '{pseudo_dir}'
tstress = .true.
tprnfor = .true.
/
&system
ibrav=0,
nat=1,
ntyp=1,
ecutwfc=60,
occupations='smearing',
smearing = 'gaussian',
degauss = 0.01,
/
&electrons
mixing_mode='plain',
diagonalization='david',
/
&ions
ion_dynamics = 'bfgs'
/

CELL_PARAMETERS (bohr)
{bbb1} {aaa2} {aaa3}
-{bbb4} {bbb5} {bbb6}
-{bbb7} -{bbb8} {bbb9}

ATOMIC_SPECIES
K  39.0983 {pseudo}

ATOMIC_POSITIONS (angstrom)
K  0   0   0

K_POINTS automatic
8 8 8 0 0 0"""
