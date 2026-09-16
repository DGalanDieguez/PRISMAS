################################################################################################
######################################## PRISMAS SCRIPT ########################################
################################################################################################
"""
- This script takes a stellar model and computes 
    * specific intensity I(lambda, mu) and its continuum I_cont(lambda, mu)
    * calibrated flux H(lambda) and its continuum H_cont(lambda), with
        H(lambda) = 0.5 * integral_0^1 I(lambda, mu) * mu dmu   (Eddington flux)

- The specific intensity is computed for 101 angles (mu values). 

- The outputs are saved as .npy files in a directory specified by the user. Finally,
  the folder with the script outputs is compressed and the uncompressed files/folder
  are removed.

----------
Parameters
----------
    --opt: string [required]
        Script mode. The script can be run in three different modes:
            - 0: Default mode
                With this mode the script reads the model located in path --modeldir 
                and with name --model and process it.
                The outputfolder and outputfiles name are defined by the script with 
                the parameters of the model and the microturbulence value.
            - 1: Multiprocessing
                With this mode the script reads all the models located in path --modeldir 
                and process them using multiprocessing.
                The outputfolder and outputfiles name are defined by the script with 
                the parameters of the model and the microturbulence value.
            - 2: HPC mode
                With this mode the script reads the model located in path --modeldir 
                and with name --model and process it.
                The outputfolder and outputfiles name are defined by the script with 
                the name of the model. Only one microturbulence value is allowed. 

    --mode: string [required]
        Type of model to process. The script can process:
            - KC: Atlas9 Kurucz model (Castelli models)
            - KM: Atlas9 Kurucz model (Meszaros models)
            - T: TLUSTY model

    --modeldir: string [required]
        Directory where the models are stored or where the model indicated by --model is stored.

    --model: string
        Name of the model. Only for mode 0 and 2.
            - ATLAS9 models : .dat files
            - TLUSTY models : .7 files

    --numpydir: string [required]
        Directory where the outputfolder will be stored. The outputfolder will contain the .npy files 
        with the specific intensity, the calibrated flux and their respective continuums.

    --wl: array [required]
        Wavelength range to compute the model in Angstroms. Format '[wv_min,wv_max]' 
        ¡¡¡IMPORTANT: No spaces between the values!!!

    --vmic: array [required]
        Microturbulence values to compute the model in km/s. Format '[vmic_1,vmic_2,...,vmic_n]' 
        ¡¡¡IMPORTANT: No spaces between the values!!!

    --dw: float [required]
        Value corresponding to the wavelength sampling in Angstroms.

    --linelist: array [optional]
        Line lists to use for the computation of the model. Format '[linelist_1,linelist_2,...,linelist_n]'.
        See below for more details on the line lists. 
        ¡¡¡IMPORTANT: No spaces between the values!!!
    
    --ncpus: string [required for opt 1]
        Number of threads in the script to use for multiprocessing. 
        The number of cpus must be less than or equal to the number of cpus available in the system.

--------
Comments
--------
    - The script can be run in three different modes: default mode, multiprocessing and HPC mode. 
      The first and the last one are similar, the difference is that in HPC mode the output folder name 
      is the same as the input model name, while in default mode the output folder name is defined by the script.
      Multiprocessing mode allows to process all the models in a directory using multiprocessing, but the user 
      must indicate the number of cpus to use.

    - The script can process both Atlas9 Kurucz models (Castelli and Meszaros models) and TLUSTY models. The script 
      reads the model parameters (temperature, gravity, metallicity, alpha enhancement and carbon abundance) from 
      the name of the model, so the name of the model must follow a specific format depending on the type of model.

    - The script uses the synple module to compute the specific intensity and the calibrated flux on the model, 
      and their respective continuums. The specific intensity is computed for 101 angles (mu values). The output 
      is saved as .npy files in a directory specified by the user. The folder with the script outputs is compressed 
      and the uncompressed folder is removed.

    - Line lists used for spectral synthesis. If no line list is provided (`linelist_array is None`), the default
      synple line lists are adopted:

        - gfATOc.19.00   (atomic transitions)
        - gfMOLsun.20.00 (molecular transitions)
        - gfTiO.20.00    (TiO transitions)
        - H2O-8.20.00    (H2O transitions)

    These are the standard line lists employed by SYNPLE, where the first file contains atomic lines and the remaining
    files contain molecular transitions. Alternatively, users may specify their own line lists, including the original 
    TLUSTY line list ('gfTLUSTYALL.dat') when consistency with TLUSTY calculations is desired.
    
    - The .npy files generated by the script follow a specific format, which depends on the type of model. 
        - For Atlas9 Kurucz models (Castelli and Meszaros models) the format is:

            T{temperature}_G{gravity}_M{metallicity}_V{vmic}_wave.npy
            T{temperature}_G{gravity}_M{metallicity}_V{vmic}_intens.npy
            T{temperature}_G{gravity}_M{metallicity}_V{vmic}_contintens.npy
            T{temperature}_G{gravity}_M{metallicity}_V{vmic}_flux.npy
            T{temperature}_G{gravity}_M{metallicity}_V{vmic}_contflux.npy

                NOTE: {metallicity} is formatted as {metallicity0}_a{alpha}_c{carbon} for Kurucz-Meszaros models and 
                      as {metallicity0}_ap{alpha} for Kurucz-Castelli models, where {metallicity0} is the metallicity 
                      of the model, {alpha} is the alpha enhancement and {carbon} is the carbon enhancement.

        - For TLUSTY models the format is:

            T{temperature}_G{gravity}_Z{metallicity}_V{vmic}_wave.npy
            T{temperature}_G{gravity}_Z{metallicity}_V{vmic}_intens.npy
            T{temperature}_G{gravity}_Z{metallicity}_V{vmic}_contintens.npy
            T{temperature}_G{gravity}_Z{metallicity}_V{vmic}_flux.npy
            T{temperature}_G{gravity}_Z{metallicity}_V{vmic}_contflux.npy

    - The script can be run in a terminal with the command "python3 prismas.py" followed by the required arguments:
            python3 prismas.py --opt 0 --mode KC --modeldir ./Examples/kurucz_castelli/ --model m0.50t49000g4.5am05k2odfnew.dat --numpydir ./Examples/kurucz_castelli/results/ --wl [3000,5000] --vmic [2,5] --dw 0.01
            python3 prismas.py --opt 1 --mode T --modeldir ./Examples/tlusty/  --numpydir ./Examples/tlusty/results/ --wl [3000,5000] --vmic [1.0,5.0] --dw 0.1 --linelist [gfTLUSTYALL.dat] --ncpus 5
            python3 prismas.py --opt 2 --mode KC --modeldir ./Examples/kurucz_castelli/ --model m0.50t49000g4.5am05ak2odfnew.dat --numpydir ./Examples/kurucz_castelli/results/ --wl [3000,5000] --vmic [10] --dw 0.01
"""
print('RUNNING PRISMAS SCRIPT')




#########################################################################################
######################################## MODULES ########################################
#########################################################################################
print(f'\nIMPORTING MODULES...')

import os, glob, re, sys
import argparse
import ast 
from contextlib import contextmanager
from multiprocessing import Pool, cpu_count
import numpy as np
from pathlib import Path
import platform
from scipy.integrate import simpson
from scipy.interpolate import PchipInterpolator
import shutil
import tarfile
import time
#
from synple import syn

print(f"\tModules successfully imported. Running on node: {platform.node()}...\n")




#################################################################################################
######################################## INPUT VARIABLES ########################################
#################################################################################################

#################### CONSOLE ####################
########## INIT ##########
parser = argparse.ArgumentParser(description='Run PRISMAS script') # Initialize the command-line argument parser


########## PARSE ARGUMENTS ##########
parser.add_argument('--opt', type=str, required=True, choices=['0', '1', '2'],
                    help='Script mode: 0 = Burros/Single mode; 1 = Multiprocessing; 2 = HPC mode')
parser.add_argument('--mode', type=str, required=True, choices=['KC', 'KM', 'T'],
                    help='Type of input model: KC (Kurucz-Castelli), KM (Kurucz-Meszaros), or T (TLUSTY)')
parser.add_argument('--ncpus', type=str, required=False,
                    help='Number of CPUs available; strictly required for mode 1')
parser.add_argument('--model', type=str, required=False,
                    help='Name of the model file. Required only for modes 0 and 2')
parser.add_argument('--modeldir', type=str, required=True,
                    help='Directory path where the stellar models are located')
parser.add_argument('--numpydir', type=str, required=True,
                    help='Directory path where output numpy arrays will be stored')
parser.add_argument('--wl', type=str, required=True,
                    help="Wavelength range array. Format: '[wv_min,wv_max]' (No spaces!)")
parser.add_argument('--vmic', type=str, required=True,
                    help="Microturbulence array. Format: '[vmic_1,...,vmic_n]' (No spaces!)")
parser.add_argument('--dw', type=str, required=True,
                    help="Wavelength step size sampling (float)")
parser.add_argument('--linelist', type=str, required=False,
                    help="Line lists to use for the model calculations")

args = parser.parse_args()
opt = args.opt


#################### DECLARE ARGUMENTS ####################
print(f'PARSING ARGUMENTS FOR MODE {opt}...')


########## MODE 0 & 2 ##########
if opt in ['0', '2']: # PARSING: Single Model Mode (0) and HPC Mode (2)
    try:
        ##### MODE #####
        mode = args.mode
        
        ##### PATH & MODEL #####
        modeldir = os.path.join(args.modeldir, '')
        modelname = args.model
        
        if modelname is None:
            raise Exception("Model name (--model) must be provided in mode 0 and mode 2.")
        else:
            full_model_path = os.path.join(modeldir, modelname) # Verify if the requested model file actually exists

            if not os.path.exists(full_model_path):
                raise Exception(f"Model {modelname} not found in directory {modeldir}")
            
        extension = Path(modelname).suffix
        if mode == 'KC' or mode == 'KM':
            if extension != '.dat':
                raise Exception(f"Invalid model extension for {mode} mode. Expected '.dat', got '{extension}'")
        elif mode == 'T':
            if extension != '.7':
                        raise Exception(f"Invalid model extension for {mode} mode. Expected '.7', got '{extension}'")

        ##### OUTPUT #####
        numpydir =  os.path.join(args.numpydir, '')
        
        ##### SPECTRA SYNTHESIS VARIABLES #####
        wave_range = ast.literal_eval(args.wl) # Safely convert string representations of lists to Python lists
        vmic_array = ast.literal_eval(args.vmic)
        if opt == '2' and len(vmic_array) != 1:
            raise Exception("Only one microturbulence value is allowed in HPC mode (opt 2).")
        dw = float(args.dw)
        linelist_array = args.linelist
        if linelist_array is not None:
            linelist_array = linelist_array[1:-1].split(",") # convert the string to a list

    except Exception as e:
        print(f"\tERROR parsing arguments for mode {opt}: {e}")
        sys.exit(1)


########## MODE 1 ##########
if opt == '1': # PARSING: Multiprocessing Mode (1)
    try:
        ##### MODE #####
        mode = args.mode
        
        ##### PATH & MODEL #####
        modeldir = os.path.join(args.modeldir, '')
        modelname = args.model
            
        ##### OUTPUT #####
        numpydir =  os.path.join(args.numpydir, '')
        
        ##### SPECTRA SYNTHESIS VARIABLES #####
        wave_range = ast.literal_eval(args.wl) # Safely convert string representations of lists to Python lists
        vmic_array = ast.literal_eval(args.vmic)
        if opt == '2' and len(vmic_array) != 1:
            raise Exception("Only one microturbulence value is allowed in HPC mode (opt 2).")
        dw = float(args.dw)
        linelist_array = args.linelist
        if linelist_array is not None:
            linelist_array = linelist_array[1:-1].split(",") # convert the string to a list

        ##### MULTIPROCESSING #####
        ncpus_available = cpu_count() # Validate core allocations for multiprocessing safety
        if not args.ncpus:
            raise Exception("Number of CPUs (--ncpus) must be provided in mode 1.")
            
        ncpus = int(args.ncpus)
        if ncpus > ncpus_available:
            raise Exception(f"Requested CPUs ({ncpus}) exceeds system limit ({ncpus_available}).")
        
    except Exception as e:
        print(f"\tERROR parsing arguments for mode {opt}: {e}")
        sys.exit(1)
            



###########################################################################################
######################################## FUNCTIONS ########################################
###########################################################################################

# ====================
def check_fileexistence(
                        filename : str
    ) -> None:
    """
    Checks if a file exists at the specified path, 
    and safely deletes it if it does. 

    ----------
    Parameters
    ----------
        filename : str
            Path and name of the file to check, and remove if it exists.
    """
    if os.path.exists(filename):
        os.remove(filename)
    else:
        pass


# ====================
def folder_creator(
                   folder: str
    ) -> None:
    """
    Validates the existence of a directory path, 
    creating it recursively if missing.

    ----------
    Parameters
    ----------
        folder : str
            Path of the directory to check, and create if it does not exist.
    """
    if not os.path.exists(folder):
        try:
            os.makedirs(folder)
        except Exception as e:
            print(f"Error creating directory {folder}: {e}")


# ====================
class IndentedStdout:
    """
    Wrapper for sys.stdout to add indentation to each line of output.
    """
    def __init__(self, original_stdout, indent="\t\t\t\t"):
        self.original_stdout = original_stdout
        self.indent = indent
        self.start_of_line = True

    def write(self, s):
        if not s:
            return
        lines = s.split('\n')
        for i, line in enumerate(lines):
            if i > 0:
                self.original_stdout.write('\n')
                self.start_of_line = True
            if line:
                if self.start_of_line:
                    self.original_stdout.write(self.indent)
                    self.start_of_line = False
                self.original_stdout.write(line)

    def flush(self):
        self.original_stdout.flush()

@contextmanager
def force_indent(indent="\t\t\t\t"):
    original = sys.stdout
    sys.stdout = IndentedStdout(original, indent)
    try:
        yield
    finally:
        sys.stdout = original


# ====================       
def process_model(
                  mode           : str, 
                  model          : str, 
                  wave_range     : np.array, 
                  vmic_array     : np.array,
                  dw             : int | float, 
                  linelist_array : np.array, 
                  numpydir       : str):
    """
    Processes an individual stellar model file: runs SYNPLE synthesis for 
    a microturbulence value, handles angular resolution grid configurations, 
    transposes output dimensions, and exports compressed NumPy array structures.

    ----------
    Parameters
    ----------
        mode : str
            Type of model to process.

        model : str
            Path and name of the stellar model file.

        wave_range : np.array
            Wavelength range to compute the model in Angstroms.

        vmic_array : np.array
            Microturbulence values to compute the model in km/s.

        dw : int | float
            Wavelength step to compute the model in Angstroms.

        linelist_array : array
            Line lists to use for the computation of the model.

        numpydir : str
            Directory where the numpy files will be stored.
    """
    try:
        print(f"\t{'='*80}")
        print(f"\tProcessing Model: {model}")
        print(f"\t{'='*80}")

        #################### TIME CONTROL ###################
        t0 = time.time()  # Monitor exact wall time processing metrics


        #################### COPY DATA ####################
        ########## DIRECTORIES ##########
        prismas_dir = os.getcwd()
        model_dir = os.path.dirname(os.path.abspath(model))

        
        ########## COPYING ##########
        if model_dir != prismas_dir: # Clean staging management: copy out-of-directory configurations locally if needed
            copy_bool = True
            base_model = os.path.basename(model)
            if mode in ['KC', 'KM']:
                dest_model = os.path.join(prismas_dir, base_model)
                if not os.path.exists(dest_model):
                    shutil.copy2(model, dest_model)
            elif mode == 'T':
                if not glob.glob(os.path.join(prismas_dir, base_model[:-2] + '*')):
                    for src in glob.glob(model[:-2] + '*'):
                        shutil.copy2(src, os.path.join(prismas_dir, os.path.basename(src)))
        else:
            copy_bool = False


        #################### MODEL PARAMETERS ####################
        model_name = os.path.basename(model) # get the name of the model

        ##########  KURUCZ MODEL : Atlas9 Kurucz-Castelli (KC) ##########
        if mode == 'KC':
            ##### METALLICITY ######
            # REGULAR #
            metallicity_model0 = model_name[0:5] + '0'

            # ALPHA ENHANCEMENT #
            if model_name[19] == 'a': # Determine alpha enhancement from fixed filename structure
                alpha_model = 'p0.400'
                metallicity_model = metallicity_model0 + '_ap0.400'
            else:
                alpha_model = 'p0.000'
                metallicity_model = metallicity_model0 + '_ap0.000'

            ##### TEMPERATURE #####
            temperature_model = model_name[6:11].lstrip('0')  # Clear leading zeros to get clean temperature value

            ###### GRAVITY #####
            gravity_model = model_name[12:15] + '0' # get the gravity of the model


        ##########  KURUCZ MODEL :Atlas9 Kurucz-Meszaros (KM) ##########
        elif mode == 'KM':
            ##### PATTERN MATCHING #####
            pattern = r"am(?P<mh>[mp]\d{2})c(?P<cm>[mp]\d{2})o(?P<am>[mp]\d{2})t(?P<teff>\d+)g(?P<logg>\d{2})"
            match = re.search(pattern, model_name)

            ##### METALLICITY #####
            # PARAMS #
            def format_abundance(x):
                sign_letter = x[0] # 'm' o 'p'
                value = round(float(x[1:]) / 10.0 * 4) / 4 # # Normalize value metrics: 03 --> 0.25
                return f"{sign_letter}{value:.3f}"

            # REGULAR #
            metallicity_model0 = format_abundance(match.group("mh"))
            
            # CARBON ENHANCEMEN #
            carbon_model        = format_abundance(match.group("cm"))
            
            # ALPHA ENHACEMENT #
            alpha_model       = format_abundance(match.group("am"))
            
            metallicity_model = f"{metallicity_model0}_a{alpha_model}_c{carbon_model}" # format the metallicity of the model

            ##### TEMPERATURE #####
            temperature_model = match.group("teff") # get the temperature of the model

            ##### GRAVITY #####
            gravity_model = f"{(float(match.group('logg')) / 10.0):.2f}"  # get the gravity of the model


        ########## TLUSTY MODEL: OSTAR2002 & BSTAR2006 grids ##########
        elif mode == 'T': # TLUSTY model
            ##### METALLICITY #####
            # REGULAR #
            metallicity_model = ""

            for char in model_name:
                if char.isdigit():
                    break
                metallicity_model += char

            star_metallicity_map = { # Decode standard metadata definitions for O-stars and B-stars
                'C': '2.000', 'G': '1.000', 'L': '0.500', 'S': '0.200', 'T': '0.100', # OSTAR2002 grids
                'V': '0.032', 'W': '0.020', 'X': '0.010', 'Y': '0.001', 'Z': '0.000',
                'BC': '2.000', 'BG': '1.000', 'BL': '0.500', 'BS': '0.200', 'BT': '0.100', # BSTAR2006 grids
                'BV': '0.032', 'BW': '0.020', 'BX': '0.010', 'BZ': '0.000'
            }
            metallicity_model = star_metallicity_map.get(metallicity_model, '0.000')

            ##### TEMPERATURE #####
            temperature_match = re.search(r'[a-zA-Z]+(\d+)g', model_name) # get the temperature of the model
            if temperature_match:
                temperature_model = temperature_match.group(1)

            ##### GRAVITY #####
            gravity_match = re.search(r'g(\d+)v', model_name) # get the gravity of the model
            if gravity_match:
                gravity_model = f"{float(gravity_match.group(1)) / 100:.2f}"


        ########## INFO ##########
        print(f"\t\tMODEL PARAMETERS ({model_name}):")
        print(f"\t\t\tEffective Temperature [K] : {temperature_model} K")
        print(f"\t\t\tSurface Gravity           : {gravity_model}")
        if mode == 'KM':
            print(f"\t\t\tMetallicity [M/H]         : {metallicity_model0}")
            print(f"\t\t\tAlpha Enhancement         : {alpha_model}")
            print(f"\t\t\tCarbon Abundance          : {carbon_model}\n")
        elif mode == 'KC':
            print(f"\t\t\tMetallicity [M/H]         : {metallicity_model}")
            print(f"\t\t\tAlpha Enhancement         : {alpha_model}\n")
        elif mode == 'T':
            print(f"\t\t\tMetallicity [Z]           : {metallicity_model}\n")

        print(f"\t\tRTE PARAMETERS ({model_name}):")
        print(f"\t\t\tWavelength range [A]      : {wave_range}")
        print(f"\t\t\tWavelength step [A]       : {dw}")
        print(f"\t\t\tMicroturbulences [km/s]   : {', '.join(map(str, vmic_array))}\n")


        #################### COMPUTATION OF THE RTE ####################
        print(f"\t\tCOMPUTING MICROTURBULENCES for {model_name}:")
        
        for index, vmic in enumerate(vmic_array):
            print(f"\n\t\t\tVMIC: {vmic} km/s for {model_name} ({index + 1} of {len(vmic_array)})")


            ########## FOLDER CREATION ##########
            ##### NAMING #####
            if opt == '0' or opt == '1': # burros mode (list) or multiprocessing
                if mode == 'KC' or mode == 'KM': # Kurucz model
                    folder_model = numpydir + 'T' + temperature_model + '_G' + gravity_model + '_M' + metallicity_model + '_V' + str(int(vmic)) + '/' # name folder for the model
                elif mode == 'T': # TLUSTY model
                    folder_model = numpydir + 'T' + temperature_model + '_G' + gravity_model + '_Z' + metallicity_model + '_V' + str(int(vmic)) + '/' # name folder for the model
            elif opt == '2': # HPC mode
                if mode == 'KC' or mode == 'KM': # Kurucz model
                    folder_model = numpydir + model_name[:-4] + '/' # name folder for the model; -4 to remove the extension of the model
                elif mode == 'T': # TLUSTY model
                    folder_model = numpydir + model_name[:-2] + '/' # name folder for the model; -4 to remove the extension of the model
            
            ##### CREATION #####
            print(f"\t\t\t\tCreating output directory ({model_name}, vmic = {vmic} km/s): {folder_model}...")
            folder_creator(folder_model) # create the directory for the model


            ########## RTE COMPUTATION ##########
            print(f'\t\t\t\tComputing the RTE for model ({model_name}, {vmic} km/s)...')
            
            ##### LINELIST #####
            if linelist_array is None:
                print(f'\t\t\t\t\tLine lists ({model_name}, vmic = {vmic} km/s) [DEFAULT]: gfATOc.19.00, gfMOLsun.20.00, gfTiO.20.00, H2O-8.20.00') # default linelists in synple (first file is atomic linelist, others molecular up to 3 files)
            else:
                print(f'\t\t\t\t\tLine lists ({model_name}, vmic = {vmic} km/s): {linelist_array}')

            ##### VARIABLES FOR SYNPLE #####
            syn_kwargs = {
                            'intensity': True, 'vmicro': float(vmic), 'dw': dw, 'save': True,
                            'synfile': f"{folder_model[:-1]}_synfile.log", 'clean': False,
                            'tmpdir': f"{folder_model[:-1]}_tmp/"
                            }
            if linelist_array is not None:
                syn_kwargs['linelist'] = linelist_array

            ##### RUNNIGN SYNPLE #####
            print(f'\t\t\t\t\tRunning synple ({model_name}, vmic = {vmic} km/s)...')
            with force_indent(indent="\t\t\t\t\t\t"):
                wave, flux, con_flux, intens, con_intens = syn(model, wave_range, **syn_kwargs)
            
            """
            NOTES
            - If syn is called with intensity=True, then the intensity and continuum intensity are also returned
            - If syn is called with clean=False, then the temporary files created by synple are not deleted.
            """


            ########## ANGULAR RESOLUTION GRID HANDLING ##########
            print(f'\t\t\t\tHandling angular resolution grid configurations ({model_name}, vmic = {vmic} km/s)...')

            ##### RESOLUTION IN MU #####
            interp_bool = False
            intens_interp = np.array([])
            con_intens_interp = np.array([])

            # CASE A: Grid computation with default synple version (10 specific mu values) #
            if intens.shape[1] == 10: 
                """
                This case handles the default synple main branch behavior where intensity is computed 
                for a sparse grid of 10 specific mu angles. 
                """
                # Info
                print(f'\t\t\t\t\tWARNING! Default brach of synple detected ({model_name}, vmic = {vmic} km/s)...')
                print(f'\t\t\t\t\t\tsynple returned an intensity with ' + str(intens.shape[1]) + ' angles values instead of 101.')
                print(f'\t\t\t\t\t\tInterpolating mu values into 101-point grid...')
                interp_bool = True

                # Params
                mu_grid_synple = [0.0001, 0.001, 0.01, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0] # Original mu values for the intensity in synple main branch
                mu_grid = np.linspace(0, 1, 101) # Target high-resolution grid of mu values (step 0.01) from 0 to 1

                # Vectorized interpolation
                """
                By specifying axis=1, PchipInterpolator applies the 10-to-101 point interpolation
                across all wavelengths (rows) simultaneously. This directly returns an array of 
                shape (len(wave), 101), completely avoiding the need for a costly for-loop or np.zeros preallocation.
                """
                intens_interp = PchipInterpolator(mu_grid_synple, intens, axis=1)(mu_grid)
                con_intens_interp = PchipInterpolator(mu_grid_synple, con_intens, axis=1)(mu_grid)

            # CASE B: Grid computation with synple version developed for PRISMAS (high-resolution mu grid of 101 points)
            elif intens.shape[1] == 101:
                print(f'\t\t\t\t\tNative 101-point grid detected ({model_name}, vmic = {vmic} km/s). No interpolation needed.')
                interp_bool = False

            # OTHER CASE
            else: 
                raise Exception(f"Unexpected intensity grid dimensions ({intens.shape[1]}) for {model_name} and microturbulence {vmic} km/s. Interpolation map undefined.")

            ##### TRANSPOSITION #####
            print(f'\t\t\t\tTransposing output arrays from [Wavelength x Mu] to [Mu x Wavelength] ({model_name}, vmic = {vmic} km/s)...')

            if interp_bool == False:
                intens_output = np.transpose(intens) # here we go from dimension len(wave) x len(mu) to len(mu) x len(wave)
                con_intens_output = np.transpose(con_intens)

            elif interp_bool == True: 
                intens_output = np.transpose(intens_interp)
                con_intens_output = np.transpose(con_intens_interp)

            ########## FLUX INTEGRATION ##########
            print(f'\t\t\t\tIntegrating flux from intensity arrays ({model_name}, vmic = {vmic} km/s)...')

            ##### VARIABLES #####
            mu_grid = np.linspace(0, 1, 101)
            working_intens = intens_interp if interp_bool else intens
            working_con_intens = con_intens_interp if interp_bool else con_intens

            ##### INTEGRATION #####
            flux_output = 0.5 * simpson(working_intens * mu_grid, mu_grid, axis=1)
            con_flux_output = 0.5 * simpson(working_con_intens * mu_grid, mu_grid, axis=1)


            #################### OUTPUTS ####################
            ########## FILES GENERATION ##########
            print(f'\t\t\t\tSaving to NumPy format arrays ({model_name}, vmic = {vmic} km/s)...')

            ##### INPUT/OUTPUT #####
            if opt in ['0', '1']:
                prefix = f"T{temperature_model}_G{gravity_model}_" + (f"M{metallicity_model}" if mode in ['KC', 'KM'] else f"Z{metallicity_model}") + f"_V{int(vmic)}"
                filename_wave = f"{folder_model}{prefix}_wave.npy"
                filename_intens = f"{folder_model}{prefix}_intens.npy"
                filename_contins = f"{folder_model}{prefix}_contintens.npy"
                filename_flux = f"{folder_model}{prefix}_flux.npy"
                filename_contflux = f"{folder_model}{prefix}_contflux.npy"
            elif opt == '2':
                base_trimmed = model_name[:-4] if mode in ['KC', 'KM'] else model_name[:-2]
                filename_wave = f"{folder_model}{base_trimmed}_wave.npy"
                filename_intens = f"{folder_model}{base_trimmed}_intens.npy"
                filename_contins = f"{folder_model}{base_trimmed}_contintens.npy"
                filename_flux = f"{folder_model}{base_trimmed}_flux.npy"
                filename_contflux = f"{folder_model}{base_trimmed}_contflux.npy"

            for path in [filename_wave, filename_intens, filename_contins, filename_flux, filename_contflux]: # Safely clean out pre-existing array footprints
                check_fileexistence(path)

            ##### SAVE OUTPUTS #####
            np.save(filename_wave, wave)
            np.save(filename_intens, intens_output)
            np.save(filename_contins, con_intens_output)
            np.save(filename_flux, flux_output)
            np.save(filename_contflux, con_flux_output)


            ########## DIRECTORY ARCHIVING & CLEANUP ##########
            print(f'\t\t\t\tCompressing output folder ({model_name}, vmic = {vmic} km/s)...')

            ##### TAR FOLDER #####
            folder_model_tar = folder_model.rstrip('/')
            check_fileexistence(f"{folder_model_tar}.tar.gz")

            ##### COMPRESS FOLDER #####
            with tarfile.open(f"{folder_model_tar}.tar.gz", "w:gz", compresslevel=1) as tar:
                tar.add(folder_model, arcname=os.path.basename(folder_model))

            shutil.rmtree(folder_model)  # Safely wipe local uncompressed directory


            ########## TEMPORARY FILES REMOVAL ##########
            if os.path.exists(folder_model_tar + '.tar.gz'): # if the compressed file exists, then remove the temporary files created by synple
                if os.path.exists(folder_model.rstrip('/') + '_tmp/'): 
                    shutil.rmtree(folder_model.rstrip('/') + '_tmp/') 
                if os.path.exists(folder_model.rstrip('/') + '_synfile.log'):
                    os.remove(folder_model.rstrip('/') + '_synfile.log')


        #################### REMOVING COPIED MODELS ####################
        if copy_bool: # Wipe local working copy configurations if staging steps were applied
            if mode in ['KC', 'KM']:
                check_fileexistence(os.path.join(prismas_dir, os.path.basename(model)))
            elif mode == 'T': # TLUSTY models
                for path in glob.glob(os.path.join(prismas_dir, os.path.basename(model[:-2]) + '*')):
                    check_fileexistence(path)


        #################### RUNTIME PERFORMANCE ####################
        ########## PARAMS ##########
        t1 = time.time()
        process_time = t1 - t0


        ########## OUTPUT ##########
        print(f"\n\t\tEXECUTION METRICS FOR {os.path.basename(model)}:")
        print(f"\t\t\tStart Time: {time.ctime(t0)}")
        print(f"\t\t\tEnd Time  : {time.ctime(t1)}")
        print(f"\t\t\tTotal Time: {time.strftime('%H:%M:%S', time.gmtime(process_time))}")

    except Exception as e:
        print('\t\tError processing model ' + str(model) + ': ' + str(e))




############################################################################################
######################################## EXECUTION #########################################
############################################################################################

#################### RUNTIME CONFIGURATIONS ####################
print(f'\nLOADING RUNTIME CONFIGURATIONS...')
print(f"\tExecution Mode        : {opt}")
print(f"\tStellar Model Type    : {mode}")
print(f"\tWavelength Boundaries : {wave_range}")
print(f"\tSource Directory      : {modeldir}")
if opt == '0':
    print(f"\tTarget File Name      : {modelname}")
print(f"\tOutput Destination    : {numpydir}")

folder_creator(numpydir)


#################### EXECUTION ####################
print('\nBEGINNING MODEL PROCESSING LOOP...')

########## BURROS MODE (list) AND HPC MODE ##########
if opt == '0' or opt == '2': # Execution Logic Block 1: Single Model (0) or Standard HPC Processing (2)
    model = modeldir + modelname 
    process_model(mode, model, wave_range, vmic_array, dw, linelist_array, numpydir)


########## BURROS MODE (multiprocessing) ##########
if opt == '1': # Execution Logic Block 2: Parallelized Multiprocessing Pool Execution (1)
    ##### MODELS #####
    if mode == 'KC' or mode == 'KM':
        model_files = glob.glob(os.path.join(modeldir, '*.dat'))
    elif mode == 'T':
        model_files = glob.glob(os.path.join(modeldir, '*.7'))

    ##### PROCESSES POOL #####
    num_processes = ncpus  # Use the number of cores indicated by the user

    with Pool(num_processes) as pool:
        # Map the process_model function to the list of model files
        pool.starmap(
                     process_model, 
                     [(mode, model, wave_range, vmic_array, dw, linelist_array, numpydir) for model in model_files]
                    )

print(f'\n\nPRISMAS PROCESSING TASK COMPLETED SUCCESSFULLY! DONE!')