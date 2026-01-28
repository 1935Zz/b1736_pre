from GEFS_helper_functions import get_one_variable_one_time_one_region_GEFS
from GFS_helper_functions import get_one_variable_one_time_one_region_GFS
from NAVGEM_helper_functions import get_one_variable_one_time_one_region_NAVGEM

def download_one_variable_one_time_one_region_one_model(latitude_min, latitude_max, longitude_min, longitude_max, region_name, year, month, day, initial_hour, forecast_hour, variable, levels, plot_directory, data_directory, model, dataset = 'B', ensemble_member = '', mult_fact = 1.0):

    if model == 'GEFS':

        return get_one_variable_one_time_one_region_GEFS(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, ensemble_member, plot_directory, data_directory, dataset = dataset)

    elif model == 'GFS':

        return get_one_variable_one_time_one_region_GFS(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, data_directory)

    elif model == 'NAVGEM':

        return get_one_variable_one_time_one_region_NAVGEM(region_name, year, month, day, initial_hour, forecast_hour, variable, levels, latitude_min, latitude_max, longitude_min, longitude_max, mult_fact, data_directory)

    else:

        raise Exception("Fatal Error: " + model + " is not a valid model")

