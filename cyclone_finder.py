from data_grabbing_functions import download_one_variable_one_time_one_region_one_model
import os
from call_fortran import get_extrema_fortran
import numpy as np

def get_squared_distance_between_two_points(x_0, y_0, x, y):

    latitude_degrees = (y + y_0) / 2.0
    latitude_radians = latitude_degrees * np.pi / 180.0

    dx = (x - x_0) * np.cos(latitude_radians) * 69.0941
    dy = (y - y_0) * 69.0941

    r_squared = dx**2.0 + dy**2.0

    return r_squared

#

def get_max_wind_of_storm(longitude_list, latitude_list, gust_list, lat_storm, lon_storm, radius_max_miles = 100):

    deltaXcheck = 3.0
    deltaYcheck = 3.0

    radius_max_miles_squared = radius_max_miles**2.0

    x_0 = lon_storm
    y_0 = lat_storm

    wind_list = []

    for i_grid in range(len(latitude_list)):

        x = longitude_list[i_grid]

        if abs(x - x_0) <= deltaXcheck: 
        
            y = latitude_list[i_grid]

            if abs(y - y_0) <= deltaYcheck:
                
                wind = gust_list[i_grid]

                latitude_degrees = (y + y_0) / 2.0
                latitude_radians = latitude_degrees * np.pi / 180.0

                dx = (x - x_0) * np.cos(latitude_radians) * 69.0941
                dy = (y - y_0) * 69.0941

                r_squared = dx**2.0 + dy**2.0

                if r_squared < radius_max_miles_squared:

                    wind_list.append(wind)

                #

    #

    if len(wind_list) == 0:

        return 0

    else:

        return max(wind_list)

#

def convert_wind_to_category(wind):

    if wind < 30:

        return -2

    elif wind < 39:

        return -1

    elif wind < 74:

        return 0

    elif wind < 96:

        return 1

    elif wind < 111:

        return 2

    elif wind < 130:

        return 3

    elif wind < 157:

        return 4

    else:

        return 5

#

class LOW:

    def __init__(self, latitude, longitude, wind, pressure, time_index, ensemble_member):

        self.latitude = latitude
        self.longitude = longitude
        self.wind = wind
        self.pressure = pressure
        self.time_index = time_index
        self.ensemble_member = ensemble_member
        self.track = -1

class TRACK:
    
    def __init__(self, initial_lat, initial_lon, initial_wind, initial_pressure, initial_time, ensemble_member):

        self.latitudes = [initial_lat]
        self.longitudes = [initial_lon]
        self.winds = [initial_wind]
        self.pressures = [initial_pressure]
        self.times = [initial_time]
        self.assigned_storm = False
        self.stormID = -1
        self.ensemble_member = ensemble_member

#

def get_tropical_cyclones_one_member_one_time(region_name, year, month, day, initial_hour, forecast_hour, latitude_min, latitude_max, longitude_min, longitude_max, ensemble_member, plot_directory, data_directory):

    outfile_name = data_directory + 'location_of_and_category_of_lows_' + region_name + '_' + year + '_' + month + '_' + day + '_' + initial_hour + '_' + forecast_hour + '_' + ensemble_member + '.dat'

    outfile_name_success = data_directory + 'location_of_and_category_of_lows_' + region_name + '_' + year + '_' + month + '_' + day + '_' + initial_hour + '_' + forecast_hour + '_' + ensemble_member + '.success'

    if os.path.isfile(outfile_name_success):

        x_list = []
        y_list = []
        category_list = []
        wind_list = []
        pressure_list = []

        with open(outfile_name,'r') as reader:

            for line in reader.readlines():

                s = line

                s_list = s.split(' ')

                x_list.append(float(s_list[0]))

                y_list.append(float(s_list[1]))

                category_list.append(int(s_list[2]))

                wind_list.append(float(s_list[3]))

                pressure_list.append(float(s_list[4].strip()))

            #

        #

        return x_list, y_list, wind_list, pressure_list

    else:

        # get mean sea level pressure
        longitude_list, latitude_list, pressure_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'MSLET', 'mean_sea_level', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, mult_fact = 0.01)

        # get vorticity at 850 mb
        longitude_list, latitude_list, vort850_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'ABSV', '850_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member)
        
        # get 500 mb to 200 mb mean temperature
        longitude_list, latitude_list, T500_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', '500_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, dataset = 'A')
        longitude_list, latitude_list, T400_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', '400_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member)
        longitude_list, latitude_list, T300_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', '300_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member)
        longitude_list, latitude_list, T200_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', '200_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, dataset = 'A')
        T_mean_list = []
        for i in range(len(longitude_list)):
            T_mean_list.append((500*T500_list[i]+400*T400_list[i]+300*T300_list[i]+200*T200_list[i])/(500.0+400+300+200))
        # get 1000 mb to 200 mb thickness
        longitude_list, latitude_list, H1000_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'HGT', '1000_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, dataset = 'A')
        longitude_list, latitude_list, H200_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'HGT', '200_mb', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, dataset = 'A')
        thickness_list = []
        for i in range(len(longitude_list)):
            thickness_list.append(H200_list[i] - H1000_list[i])
        #
        # find the local minima in MSLP and the local maxima in 850 mb vorticity, 500 mb to 200 mb temperatute, and 1000 mb to 200 mb thickness
        pressure_minima_x, pressure_minima_y, pressure_minima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, pressure_list, 'min', data_directory, model_resolution = 0.5)
        vorticity_maxima_x, vorticity_maxima_y, vorticity_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, vort850_list, 'max', data_directory, model_resolution = 0.5, filter_data = True, filter_value = 3.5e-5)
        temperature_maxima_x, temperature_maxima_y, temperature_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, T_mean_list, 'max', data_directory, model_resolution = 0.5)
        thickness_maxima_x, thickness_maxima_y, thickness_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, thickness_list, 'max', data_directory, model_resolution = 0.5)
        # for each pressure minima find the closest vorticity maxima
        # a pressure minima is a possible storm if the vorticity maxima is within 200 miles of the pressure minima and the max vorticity is at least 3.5e-5 s^-1
        possible_storm_list = [False for i in range(len(pressure_minima_x))]
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            r2_min = 1.0e30
            for j in range(len(vorticity_maxima_x)):
                x_vort = vorticity_maxima_x[j]
                y_vort = vorticity_maxima_y[j]
                r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_vort, y_vort)
                if r2 < r2_min:
                    r2_min = r2
                    j_min = j
                #
            #
            if vorticity_maxima_value[j_min]/3.5e-5 >= 1.0 and np.sqrt(r2_min) < 200.0:
                possible_storm_list[i] = True
            #
        #
        storm_count = 0
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                storm_count += 1
                r2_min = 1.0e30
                for j in range(len(temperature_maxima_x)):
                    x_temperature = temperature_maxima_x[j]
                    y_temperature = temperature_maxima_y[j]
                    r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_temperature, y_temperature)
                    if r2 < r2_min:
                        r2_min = r2
                        j_min = j
                #
                if np.sqrt(r2_min) > 200.0:
                    possible_storm_list[i] = False
            #
        #
        storm_count = 0
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                storm_count += 1
                # find closest thickness maxima
                r2_min = 1.0e30
                for j in range(len(thickness_maxima_x)):
                    x_thickness = thickness_maxima_x[j]
                    y_thickness = thickness_maxima_y[j]
                    r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_thickness, y_thickness)
                    if r2 < r2_min:
                        r2_min = r2
                        j_min = j
                #
                if np.sqrt(r2_min) > 200.0:
                    possible_storm_list[i] = False
            #
        #
        longitude_list, latitude_list, gust_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'GUST', 'surface', plot_directory, data_directory, 'GEFS', ensemble_member = ensemble_member, mult_fact = 2.23694)
        storm_x_list = []
        storm_y_list = []
        storm_wind_list = []
        storm_pressure_list = []
        storm_category_list = []
        storm_count = 0
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                storm_count += 1
                print('Getting Max Wind of Storm')
                max_wind = get_max_wind_of_storm(longitude_list, latitude_list, gust_list, y_pressure, x_pressure)
                print('Finished Getting Max Wind of Storm')
                storm_x_list.append(x_pressure)
                storm_y_list.append(y_pressure)
                storm_wind_list.append(max_wind)
                storm_pressure_list.append(pressure_minima_value[i])
                storm_category_list.append(convert_wind_to_category(max_wind))

            #

        #

        f = open(outfile_name, "w")
            
        for i in range(len(storm_x_list)):

            f.write(str(storm_x_list[i]) + ' ' + str(storm_y_list[i]) + ' ' + str(storm_category_list[i]) + ' ' + str(storm_wind_list[i]) + ' ' + str(storm_pressure_list[i]) + '\n')

        #

        f.close()

        g = open(outfile_name_success, "w")
        g.write("success")
        g.close()

        return storm_x_list, storm_y_list, storm_wind_list, storm_pressure_list

def create_tracks_one_member(storm_x_matrix, storm_y_matrix, storm_wind_matrix, storm_pressure_matrix, ensemble_member):
    # use 125 miles for max distance between two points on a storm 6 hours apart
    track_list = []
    N_tracks = 0
    # create a matrix of low pressure objects
    low_matrix = [[] for i in range(len(storm_x_matrix))]
    for i_time in range(len(storm_x_matrix)):
        print('At time ',i_time,' there are ',len(storm_x_matrix[i_time]),' storms')
        for i in range(len(storm_x_matrix[i_time])):
            low_matrix[i_time].append(LOW(storm_y_matrix[i_time][i], storm_x_matrix[i_time][i], storm_wind_matrix[i_time][i], storm_pressure_matrix[i_time][i], i_time, ensemble_member))
    # if any low pressure areas exist at the initial time then create new tracks for them
    for i in range(len(storm_x_matrix[0])):
        track = TRACK(storm_y_matrix[0][i], storm_x_matrix[0][i], storm_wind_matrix[0][i], storm_pressure_matrix[0][i], 0, ensemble_member)
        low_matrix[0][i].track = N_tracks
        track_list.append(track)
        N_tracks += 1
    # at the second time loop over lows and find the nearest low at the previous time. If this is more than 125 miles away then create a new track. If this is less than 125 miles away and no other storm at this time is closer add to the track. If this is less than 125 miles away and there is a closer storm at this time create a new track.
    for i_time_current in range(1,len(storm_x_matrix)):
        i_time_earlier = i_time_current - 1
        #i_time_current = 1
        for i_low_now in range(len(storm_x_matrix[i_time_current])):
            x1 = storm_x_matrix[i_time_current][i_low_now]
            y1 = storm_y_matrix[i_time_current][i_low_now]
            r2_min = 1.0e30
            for i_low_earlier in range(len(storm_x_matrix[i_time_earlier])):
                x2 = storm_x_matrix[i_time_earlier][i_low_earlier]
                y2 = storm_y_matrix[i_time_earlier][i_low_earlier]
                r2 = get_squared_distance_between_two_points(x1, y1, x2, y2)
                if r2 < r2_min:
                    r2_min = r2
                    j_min = i_low_earlier
                #
            #
            if np.sqrt(r2_min) > 125.0:
                track = TRACK(y1, x1, storm_wind_matrix[i_time_current][i_low_now], storm_pressure_matrix[i_time_current][i_low_now], i_time_current, ensemble_member)
                low_matrix[i_time_current][i_low_now].track = N_tracks
                track_list.append(track)
                N_tracks += 1
            else:
                trackID = low_matrix[i_time_earlier][j_min].track
                low_matrix[i_time_current][i_low_now].track = trackID
                #print('j_min = ',j_min,' trackID = ',trackID,' len(track_list) = ',len(track_list))
                track_list[trackID].latitudes.append(y1)
                track_list[trackID].longitudes.append(x1)
                track_list[trackID].winds.append(storm_wind_matrix[i_time_current][i_low_now])
                track_list[trackID].pressures.append(storm_pressure_matrix[i_time_current][i_low_now])
                track_list[trackID].times.append(i_time_current)

    #

    return track_list

    #for i_track in range(len(track_list)):
        #print('Track Number ',i_track,' has ',len(track_list[i_track].longitudes),' data points')
#

def get_tracks_all_members(region_name, year, month, day, initial_hour, hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, plot_directory, data_directory):

    track_matrix = []

    storm_x_matrix = []
    storm_y_matrix = []
    storm_wind_matrix = []
    storm_pressure_matrix = []

    N_ensembles = 30
    for i in range(1,N_ensembles + 1):
        q_ensemble = i - 1
        if i < 10:
            ensemble_member = '0' + str(i)
        else:
            ensemble_member = str(i)
        #

        for i_time in range(hour_min, hour_max + hour_step, hour_step):

            forecast_hour = str(i_time)

            storm_x_list, storm_y_list, storm_wind_list, storm_pressure_list = get_tropical_cyclones_one_member_one_time(region_name, year, month, day, initial_hour, forecast_hour, latitude_min, latitude_max, longitude_min, longitude_max, ensemble_member, plot_directory, data_directory)
            storm_x_matrix.append(storm_x_list)
            storm_y_matrix.append(storm_y_list)
            storm_wind_matrix.append(storm_wind_list)
            storm_pressure_matrix.append(storm_pressure_list)
        #
        track_list = create_tracks_one_member(storm_x_matrix, storm_y_matrix, storm_wind_matrix, storm_pressure_matrix, ensemble_member)
        track_matrix.append(track_list)
    #
    return track_matrix

def get_tropical_cyclones_one_time_GFS_NAVGEM(region_name, year, month, day, initial_hour, forecast_hour, latitude_min, latitude_max, longitude_min, longitude_max, model_name, plot_directory, data_directory):
    """Get tropical cyclones for GFS or NAVGEM model at one time step.
    
    Differences from GEFS:
    1. For NAVGEM, skip 850 mb vorticity criteria
    2. For GFS and NAVGEM, wind speed is sqrt(u^2 + v^2) from 10m UGRD and VGRD
    """
    model_id = model_name + '_' + year + month + day + initial_hour
    outfile_name = data_directory + 'location_of_and_category_of_lows_' + region_name + '_' + year + '_' + month + '_' + day + '_' + initial_hour + '_' + forecast_hour + '_' + model_id + '.dat'
    outfile_name_success = data_directory + 'location_of_and_category_of_lows_' + region_name + '_' + year + '_' + month + '_' + day + '_' + initial_hour + '_' + forecast_hour + '_' + model_id + '.success'

    if os.path.isfile(outfile_name_success):
        x_list = []
        y_list = []
        wind_list = []
        pressure_list = []
        with open(outfile_name,'r') as reader:
            for line in reader.readlines():
                s = line
                s_list = s.split(' ')
                x_list.append(float(s_list[0]))
                y_list.append(float(s_list[1]))
                wind_list.append(float(s_list[3]))
                pressure_list.append(float(s_list[4].strip()))
        return x_list, y_list, wind_list, pressure_list
    else:
        # Get surface pressure - MSLET for GFS, PRMSL for NAVGEM
        if model_name == 'GFS':
            pressure_var = 'MSLET'
            pressure_level = 'mean_sea_level'
            pressure_mult = 0.01
        else:  # NAVGEM
            pressure_var = 'PRMSL'
            pressure_level = 'mean sea level'
            pressure_mult = 0.01
        
        longitude_list, latitude_list, pressure_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, pressure_var, pressure_level, plot_directory, data_directory, model_name, mult_fact = pressure_mult)
        
        # Get vorticity at 850 mb - skip for NAVGEM
        if model_name == 'GFS':
            longitude_list, latitude_list, vort850_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'ABSV', '850_mb', plot_directory, data_directory, model_name)
        else:  # NAVGEM - skip vorticity
            vort850_list = [0.0] * len(longitude_list)  # Dummy list, won't be used
        
        # Get 500 mb to 200 mb mean temperature
        if model_name == 'GFS':
            temp_levels = ['500_mb', '400_mb', '300_mb', '200_mb']
        else:  # NAVGEM - replace underscores with spaces
            temp_levels = ['500 mb', '400 mb', '300 mb', '200 mb']
        
        longitude_list, latitude_list, T500_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', temp_levels[0], plot_directory, data_directory, model_name)
        longitude_list, latitude_list, T400_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', temp_levels[1], plot_directory, data_directory, model_name)
        longitude_list, latitude_list, T300_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', temp_levels[2], plot_directory, data_directory, model_name)
        longitude_list, latitude_list, T200_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'TMP', temp_levels[3], plot_directory, data_directory, model_name)
        T_mean_list = []
        for i in range(len(longitude_list)):
            T_mean_list.append((500*T500_list[i]+400*T400_list[i]+300*T300_list[i]+200*T200_list[i])/(500.0+400+300+200))
        
        # Get 1000 mb to 200 mb thickness
        if model_name == 'GFS':
            hgt_levels = ['1000_mb', '200_mb']
        else:  # NAVGEM
            hgt_levels = ['1000 mb', '200 mb']
        
        longitude_list, latitude_list, H1000_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'HGT', hgt_levels[0], plot_directory, data_directory, model_name)
        longitude_list, latitude_list, H200_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'HGT', hgt_levels[1], plot_directory, data_directory, model_name)
        thickness_list = []
        for i in range(len(longitude_list)):
            thickness_list.append(H200_list[i] - H1000_list[i])
        
        # Find extrema
        pressure_minima_x, pressure_minima_y, pressure_minima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, pressure_list, 'min', data_directory, model_resolution = 0.5)
        
        if model_name == 'GFS':
            vorticity_maxima_x, vorticity_maxima_y, vorticity_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, vort850_list, 'max', data_directory, model_resolution = 0.5, filter_data = True, filter_value = 3.5e-5)
        else:  # NAVGEM - skip vorticity check
            vorticity_maxima_x = []
            vorticity_maxima_y = []
            vorticity_maxima_value = []
        
        temperature_maxima_x, temperature_maxima_y, temperature_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, T_mean_list, 'max', data_directory, model_resolution = 0.5)
        thickness_maxima_x, thickness_maxima_y, thickness_maxima_value = get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, thickness_list, 'max', data_directory, model_resolution = 0.5)
        
        # For each pressure minima, find the closest vorticity maxima (skip for NAVGEM)
        possible_storm_list = [False for i in range(len(pressure_minima_x))]
        if model_name == 'GFS':
            for i in range(len(pressure_minima_x)):
                x_pressure = pressure_minima_x[i]
                y_pressure = pressure_minima_y[i]
                r2_min = 1.0e30
                for j in range(len(vorticity_maxima_x)):
                    x_vort = vorticity_maxima_x[j]
                    y_vort = vorticity_maxima_y[j]
                    r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_vort, y_vort)
                    if r2 < r2_min:
                        r2_min = r2
                        j_min = j
                if vorticity_maxima_value[j_min]/3.5e-5 >= 1.0 and np.sqrt(r2_min) < 200.0:
                    possible_storm_list[i] = True
        else:  # NAVGEM - all pressure minima are possible storms initially
            possible_storm_list = [True for i in range(len(pressure_minima_x))]
        
        # Check temperature maxima
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                r2_min = 1.0e30
                for j in range(len(temperature_maxima_x)):
                    x_temperature = temperature_maxima_x[j]
                    y_temperature = temperature_maxima_y[j]
                    r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_temperature, y_temperature)
                    if r2 < r2_min:
                        r2_min = r2
                        j_min = j
                if np.sqrt(r2_min) > 200.0:
                    possible_storm_list[i] = False
        
        # Check thickness maxima
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                r2_min = 1.0e30
                for j in range(len(thickness_maxima_x)):
                    x_thickness = thickness_maxima_x[j]
                    y_thickness = thickness_maxima_y[j]
                    r2 = get_squared_distance_between_two_points(x_pressure, y_pressure, x_thickness, y_thickness)
                    if r2 < r2_min:
                        r2_min = r2
                        j_min = j
                if np.sqrt(r2_min) > 200.0:
                    possible_storm_list[i] = False
        
        # Get wind speed - for GFS and NAVGEM, calculate sqrt(u^2 + v^2) from 10m UGRD and VGRD
        if model_name == 'GFS':
            u_level = '10_m_above_ground'
            v_level = '10_m_above_ground'
        else:  # NAVGEM
            u_level = '10 m above ground'
            v_level = '10 m above ground'
        
        longitude_list, latitude_list, u_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'UGRD', u_level, plot_directory, data_directory, model_name, mult_fact = 2.23694)
        longitude_list, latitude_list, v_list = download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, 'VGRD', v_level, plot_directory, data_directory, model_name, mult_fact = 2.23694)
        
        # Calculate wind speed as sqrt(u^2 + v^2)
        wind_list = []
        for i in range(len(u_list)):
            wind_list.append(np.sqrt(u_list[i]**2 + v_list[i]**2))
        
        storm_x_list = []
        storm_y_list = []
        storm_wind_list = []
        storm_pressure_list = []
        storm_category_list = []
        for i in range(len(pressure_minima_x)):
            x_pressure = pressure_minima_x[i]
            y_pressure = pressure_minima_y[i]
            if possible_storm_list[i]:
                print('Getting Max Wind of Storm')
                max_wind = get_max_wind_of_storm(longitude_list, latitude_list, wind_list, y_pressure, x_pressure)
                print('Finished Getting Max Wind of Storm')
                storm_x_list.append(x_pressure)
                storm_y_list.append(y_pressure)
                storm_wind_list.append(max_wind)
                storm_pressure_list.append(pressure_minima_value[i])
                storm_category_list.append(convert_wind_to_category(max_wind))

        f = open(outfile_name, "w")
        for i in range(len(storm_x_list)):
            f.write(str(storm_x_list[i]) + ' ' + str(storm_y_list[i]) + ' ' + str(storm_category_list[i]) + ' ' + str(storm_wind_list[i]) + ' ' + str(storm_pressure_list[i]) + '\n')
        f.close()

        g = open(outfile_name_success, "w")
        g.write("success")
        g.close()

        return storm_x_list, storm_y_list, storm_wind_list, storm_pressure_list

def get_tracks_one_model(region_name, year, month, day, initial_hour, hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, model_name, plot_directory, data_directory):
    """Get tracks for a single model (GFS or NAVGEM, not ensemble)."""
    track_list = []
    storm_x_matrix = []
    storm_y_matrix = []
    storm_wind_matrix = []
    storm_pressure_matrix = []
    
    for i_time in range(hour_min, hour_max + hour_step, hour_step):
        forecast_hour = str(i_time)
        storm_x_list, storm_y_list, storm_wind_list, storm_pressure_list = get_tropical_cyclones_one_time_GFS_NAVGEM(region_name, year, month, day, initial_hour, forecast_hour, latitude_min, latitude_max, longitude_min, longitude_max, model_name, plot_directory, data_directory)
        storm_x_matrix.append(storm_x_list)
        storm_y_matrix.append(storm_y_list)
        storm_wind_matrix.append(storm_wind_list)
        storm_pressure_matrix.append(storm_pressure_list)
    
    model_id = model_name + '_' + year + month + day + initial_hour
    track_list = create_tracks_one_member(storm_x_matrix, storm_y_matrix, storm_wind_matrix, storm_pressure_matrix, model_id)
    return track_list


        
        
