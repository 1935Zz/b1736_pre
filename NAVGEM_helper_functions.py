import os

def replace_space_with_underscore(string):

    string_out = ''

    for i in range(len(string)):

        if string[i] == ' ':

            string_out += '_'

        else:

            string_out += string[i]

        #

    #

    return string_out

    

def get_one_variable_one_time_one_region_NAVGEM(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, data_directory):

    if len(forecast_hour) == 2:

        forecast_hour_url = '0' + forecast_hour

    elif len(forecast_hour) == 1:

        forecast_hour_url = '00' + forecast_hour

    else:

        forecast_hour_url = forecast_hour

    #

    url = 'https://nomads.ncep.noaa.gov/pub/data/nccf/com/fnmoc/prod/navgem.' + year + month + day + '/navgem_' + year + month + day + initial_hour + 'f' + forecast_hour_url + '.grib2'

    filename = data_directory + 'navgem_' + year + month + day + initial_hour + 'f' + forecast_hour_url + '.grib2'

    if not os.path.isfile(filename):

        os.system('wget --no-check-certificate ' + url + ' -O ' + filename)

    #

    filename2 = data_directory + 'navgem_' + year + month + day + initial_hour + 'f' + forecast_hour + '_reduced_file.grib2'

    Linux_command = "wgrib2 " + filename + " -s | egrep '(:" + variable + ":|:"+levels+":)' | wgrib2 -i " + filename + " -grib " + filename2

    os.system(Linux_command)

    file_name_with_text_data = data_directory + 'navgem_' + year + month + day + initial_hour + 'f' + forecast_hour + '_' + replace_space_with_underscore(variable) + '_' + replace_space_with_underscore(levels) + '.dat'

    if not os.path.isfile(file_name_with_text_data):

        Linux_command = "wgrib2 " + filename2 + " -s | grep ':"+variable+":"+levels+":' | wgrib2 -i " + filename2 + " -spread " + file_name_with_text_data

        os.system(Linux_command)

    #

    lat_list = []
    lon_list = []
    value_list = []
    with open(file_name_with_text_data,'r') as reader:
        iii = 0
        for line in reader.readlines():
            iii += 1
            if iii > 1:
                s_list = line.split(',')
                if len(s_list) >= 3:
                    lon_val = float(s_list[0])
                    lat_val = float(s_list[1])
                    if lon_val >= longitude_min and lon_val <= longitude_max:
                        if lat_val >= latitude_min and lat_val <= latitude_max:
                            lon_list.append(lon_val)
                            lat_list.append(lat_val)
                            value_list.append(float(s_list[2])*mult_fact)
    #
    return lon_list, lat_list, value_list
#
