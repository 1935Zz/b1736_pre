This code downloads GEFS model data and then uses it to plot tropical cyclone tracks. The GEFS model is an ensemble model meaning that it is a collection of models. There are 30 models and each one produces a tropical cyclone track (if the cyclone exists in that model). The plot produced is called a spaghetti plot since all 30 tracks are plotted and they look like spaghetti noodles. The tracks are colored by intensity (wind speed) and information about timing can be found from the fact that we make a plot that shows the tracks from the beginning of the run to a given time with the time advanced 6 hours each plot. This code is in the process of being modified to also allow tracks from the GFS and NAVGEM models. However, at the current time while the code exists to get the data there is no code to process or plot it.

In order to run this program you need the following installed:

1. Python 3

2. Matplotlib, Numpy, and Basemap installed on Python

3. wgrib2

4. Perl

5. curl

6. wget (optional but will be needed in future versions that find NAVGEM tracks)

7. gfortran (or some way to compile Fortran code)

Before running the program the following actions need to be taken:

1. Create two directories, one for data files and one for plots.

2. Compile the Fortran code in find_extrema.F90 into the program find_extrema.exe. Using gfortran this is done by

     gfortran find_extrema.F90 -O3 -Wall -ffree-line-length-512 -o find_extrema.exe

3. Open cyclone_main.py and set the following variables:

     a. plot_directory = directory created to store plots

     b. data_directory = directory to store data files that have been downloaded as well as processed data

     c. year, month, day, and initial_hour are set to the time the model was initialized.

     d. Choose which basins to plot by uncommenting region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name)) immediately following the basin data. You can also create your own basins by manually setting the latitude and longitude range and giving the basin a unique name.

     e. The final times to be plotted. "hour_max_list = [i for i in range(12, 390, 6)]" would mean that we make a plot from hour 6 to hour hour_max_list[i] where hour_max_list[i] can be 12, 18, 24, ..., or 384.

Once these actions have been completed you can run the program with the command:

     python3.8 cyclone_main.py

Note that a lot of files will be written to the data directory. You will need to periodically delete them to avoid your hard drive from becoming full. 
