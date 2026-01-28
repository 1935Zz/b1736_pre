import os
import sys
import time as time_module

def download_one_variable_one_time_GEFS(year, month, day, initial_hour, forecast_hour, variable, levels, ensemble_member, plot_directory, data_directory):

    secondsToWait = 30

    # construct a 3-digit forecast_hour_string

    if len(forecast_hour) == 1:

        forecast_hour_string = '00' + forecast_hour

    elif len(forecast_hour) == 2:

        forecast_hour_string = '0' + forecast_hour

    else:

        forecast_hour_string = forecast_hour

    # use the pearl script to get the data from the servers

    unix_command = 'perl get_GEFS.pl ' + year + month + day + initial_hour + ' ' + forecast_hour + ' ' + variable + ' ' + levels + ' ' + ensemble_member

    original_data_file_name = 'gep' + ensemble_member + '.t' + initial_hour + 'z.pgrb2b.0p50.f' + forecast_hour_string + '.' + variable

    new_data_file_name = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_' + levels + '_' + ensemble_member

    # if the file has already been downloaded and renamed exit

    if os.path.isfile(new_data_file_name):

        return

    #

    for i_try in range(10000):

        # make an attempt to download the data

        os.system(unix_command)

        # if the attempt was successful rename the file storing the data and exit the function otherwise try again in 30 seconds

        if os.path.isfile(original_data_file_name):

            unix_command = 'mv ' + original_data_file_name + ' ' + new_data_file_name

            f = open(new_data_file_name + 'status.txt', "w")
            f.write("success")
            f.close()

            os.system(unix_command)

            return

        else:

            #print('Warning: Could not Download '+original_data_file_name+'. Will Try Again in '+str(secondsToWait)+' seconds.')

            time_module.sleep(secondsToWait)

            if secondsToWait > 30:

                secondsToWait = 30

#

def download_one_variable_one_time_GEFS_A(year, month, day, initial_hour, forecast_hour, variable, levels, ensemble_member, plot_directory, data_directory):

    secondsToWait = 30

    # construct a 3-digit forecast_hour_string

    if len(forecast_hour) == 1:

        forecast_hour_string = '00' + forecast_hour

    elif len(forecast_hour) == 2:

        forecast_hour_string = '0' + forecast_hour

    else:

        forecast_hour_string = forecast_hour

    # use the pearl script to get the data from the servers

    unix_command = 'perl get_GEFSA.pl ' + year + month + day + initial_hour + ' ' + forecast_hour + ' ' + variable + ' ' + levels + ' ' + ensemble_member

    original_data_file_name = 'gep' + ensemble_member + '.t' + initial_hour + 'z.pgrb2a.0p50.f' + forecast_hour_string + '.' + variable

    new_data_file_name = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_' + levels + '_' + ensemble_member

    # if the file has already been downloaded and renamed exit

    if os.path.isfile(new_data_file_name):

        return

    #

    for i_try in range(10000):

        # make an attempt to download the data

        os.system(unix_command)

        # if the attempt was successful rename the file storing the data and exit the function otherwise try again in 30 seconds

        if os.path.isfile(original_data_file_name):

            unix_command = 'mv ' + original_data_file_name + ' ' + new_data_file_name

            f = open(new_data_file_name + 'status.txt', "w")
            f.write("success")
            f.close()

            os.system(unix_command)

            return

        else:

            #print('Warning: Could not Download '+original_data_file_name+'. Will Try Again in '+str(secondsToWait)+' seconds.')

            time_module.sleep(secondsToWait)

            #secondsToWait *= 2

            if secondsToWait > 30:

                secondsToWait = 30

#


def get_one_variable_one_time_one_region_GEFS(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, ensemble_member, plot_directory, data_directory, dataset = 'B'):

    secondsToWait = 30 

    if longitude_min < 0.0 and longitude_max > 0.0:

        make_longitudes_positive = False

    else:

        make_longitudes_positive = True

    #

    file_IN = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_' + levels + '_' + ensemble_member

    file_OUT = data_directory + 'extracted_model_results_' + forecast_hour + '_' + variable + '_' + ensemble_member + '.txt'

    for i_try in range(10000):

        if dataset == 'B':

            download_one_variable_one_time_GEFS(year, month, day, initial_hour, forecast_hour, variable, levels, ensemble_member, plot_directory, data_directory)

        else:

            download_one_variable_one_time_GEFS_A(year, month, day, initial_hour, forecast_hour, variable, levels, ensemble_member, plot_directory, data_directory)

        #

        if os.path.isfile(file_IN + 'status.txt'):

            break

        else:

            print('cannot find file ',file_IN)

            

            time_module.sleep(secondsToWait)

    #

    unix_command = 'wgrib2 ' + file_IN + ' -undefine out-box ' + str(longitude_min) + ':' + str(longitude_max) + ' ' + str(latitude_min) + ':' + str(latitude_max) + ' -csv ' + file_OUT

    os.system(unix_command)

    longitude_list = []

    latitude_list = []

    value_list = []

    with open(file_OUT,'r') as reader:

        for line in reader.readlines():

            s = line

            s_list = s.split(",")

            try:
                lon_real = float(s_list[4])
            except:
                print('s_list = ',s_list)
                sys.exit()
            
            if lon_real < 0.0 and make_longitudes_positive:
                
                lon_real += 360.0

            #

            lat_real = float(s_list[5])

            s_value_before = s_list[6]

            s_value_list = s_value_before.split("\n")

            value_real = float(s_value_list[0])

            longitude_list.append(lon_real)

            latitude_list.append(lat_real)

            value_list.append(value_real * mult_fact)

    #

    return longitude_list, latitude_list, value_list
