from cyclone_plotting import make_one_tropical_cyclone_track_plot, make_one_tropical_cyclone_track_plot_by_model

# directory where plots are saved
plot_directory = '/home/15129/MyAIJob/May212025/Plots/'

# directory where data files are downloaded to
data_directory = '/home/15129/MyAIJob/May212025/Data/'

class REGION:
    
    def __init__(self, latitude_min, latitude_max, longitude_min, longitude_max, region_name):

        self.latitude_min = latitude_min
        self.latitude_max = latitude_max
        self.longitude_min = longitude_min
        self.longitude_max = longitude_max
        self.region_name = region_name


# model runs - can specify multiple models, each with its own initial date and time
models_config = [
    {
        'model': 'GEFS',
        'year': '2025',
        'month': '05',
        'day': '27',
        'initial_hour': '12'
    },
    # Add more models as needed:
    # {
    #     'model': 'GFS',
    #     'year': '2025',
    #     'month': '05',
    #     'day': '27',
    #     'initial_hour': '12'
    # },
    # {
    #     'model': 'NAVGEM',
    #     'year': '2025',
    #     'month': '05',
    #     'day': '27',
    #     'initial_hour': '12'
    # }
]

# regions
region_list = []

latitude_min = -40.0
latitude_max = 40.0
longitude_min = 30.0
longitude_max = 130.0
region_name = 'Indian_Ocean'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = 0.0
latitude_max = 35.0
longitude_min = 360 - 140.0
longitude_max = 360 - 80.0
region_name = 'East_Pacific'
region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = 0.0
latitude_max = 35.0
longitude_min = 170.0
longitude_max = 360 - 130.0
region_name = 'Central_Pacific'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = 0.0
latitude_max = 60.0
longitude_min = 90.0
longitude_max = 360 - 160.0
region_name = 'West_Pacific'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = -50.0
latitude_max = 0.0
longitude_min = 130.0
longitude_max = 360 - 140.0
region_name = 'South_Pacific'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = 0.0
latitude_max = 60.0
longitude_min = 360 - 110.0
longitude_max = 359.0
region_name = 'North_Atlantic'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

latitude_min = -90.0
latitude_max = 90.0
longitude_min = 0.0
longitude_max = 360.0
region_name = 'Global'
#region_list.append(REGION(latitude_min, latitude_max, longitude_min, longitude_max, region_name))

# time range
hour_min = 6
hour_step = 6
hour_max_list = [i for i in range(12, 390, 6)]

for i_day in range(len(hour_max_list)):

    hour_max = hour_max_list[i_day]

    for i_region in range(len(region_list)):

        region_name = region_list[i_region].region_name
        latitude_min = region_list[i_region].latitude_min
        latitude_max = region_list[i_region].latitude_max
        longitude_min = region_list[i_region].longitude_min
        longitude_max = region_list[i_region].longitude_max

        # Plot tracks colored by intensity for each model
        for model_config in models_config:
            if model_config['model'] == 'GEFS':
                make_one_tropical_cyclone_track_plot(region_name, model_config['year'], model_config['month'], model_config['day'], model_config['initial_hour'], hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, plot_directory, data_directory)
        
        # Plot all tracks colored by model
        make_one_tropical_cyclone_track_plot_by_model(region_name, models_config, hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, plot_directory, data_directory)
