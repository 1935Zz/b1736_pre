import os
import sys
import time as time_module

def download_one_variable_one_time_GFS(year, month, day, initial_hour, forecast_hour, variable, levels, region_name, data_directory):

    if len(forecast_hour) == 1:

        forecast_hour_string = '00' + forecast_hour

    elif len(forecast_hour) == 2:

        forecast_hour_string = '0' + forecast_hour

    else:

        forecast_hour_string = forecast_hour

    #

    # use the pearl script to get the data from the servers

    unix_command = 'perl get_parallel.pl ' + year + month + day + initial_hour + ' ' + forecast_hour + ' ' + variable + ' ' + levels

    original_data_file_name = 'gfs.t' + initial_hour + 'z.pgrb2.0p25.f' + forecast_hour_string + '.' + variable

    new_data_file_name = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_' + levels

    # if the file has already been downloaded and renamed exit

    if os.path.isfile(new_data_file_name):

        return

    #

    secondsToWait = 30

    for i_try in range(10000):

        os.system(unix_command)

        if os.path.isfile(original_data_file_name):

            unix_command = 'mv ' + original_data_file_name + ' ' + new_data_file_name

            f = open(new_data_file_name + 'status.txt', "w")
            f.write("success")
            f.close()

            os.system(unix_command)

            return

        else:

            print('Warning: Could not Download '+original_data_file_name+'. Will Try Again in '+str(secondsToWait)+' seconds.')

            time_module.sleep(secondsToWait)

#

def remove_data_from_grib_file2(file_name_old, file_name_new, grep_expression):

    unix_command = 'wgrib2 ' + file_name_old + ' -s | egrep \'(' + grep_expression + ')\' | wgrib2 -i ' + file_name_old + ' -grib ' + file_name_new

    os.system(unix_command)

#

def get_one_variable_one_time_one_region_GFS(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, data_directory, grep_expression = ''):

    if longitude_min < 0.0 and longitude_max > 0.0:

        make_longitudes_positive = False

    else:

        make_longitudes_positive = True

    #

    download_one_variable_one_time_GFS(year, month, day, initial_hour, forecast_hour, variable, levels, region_name, data_directory)

    file_name_old = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_' + levels

    file_name_new = data_directory + 'ANY_REGION_' + year + month + day + initial_hour + '_' + forecast_hour + '_' + variable + '_REDUCED'

    if grep_expression != '':
        remove_data_from_grib_file2(file_name_old, file_name_new, grep_expression)
    else:
        print('copying file')
        os.system('cp '+file_name_old+' '+file_name_new)

    file_IN = file_name_new

    file_OUT = data_directory + 'extracted_model_results_' + forecast_hour + '_' + variable + '_reduced.txt'

    unix_command = 'wgrib2 ' + file_IN + ' -undefine out-box ' + str(longitude_min) + ':' + str(longitude_max) + ' ' + str(latitude_min) + ':' + str(latitude_max) + ' -csv ' + file_OUT

    os.system(unix_command)

    longitude_list = []

    latitude_list = []

    value_list = []

    with open(file_OUT,'r') as reader:

        for line in reader.readlines():

            s = line

            s_list = s.split(",")

            lon_real = float(s_list[4])
            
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

#
