import os

def get_extrema_fortran(latitude_min, latitude_max, longitude_min, longitude_max, longitude_list, latitude_list, value_list, min_or_max, data_directory, model_resolution = 0.5, filter_data = False, filter_value = 0):

    N_x = int(round((longitude_max - longitude_min) / model_resolution))
    N_y = int(round((latitude_max - latitude_min) / model_resolution))

    N = len(value_list)

    f = open(data_directory + 'DataToAnalyze.dat', "w")

    f.write(str(N_x) + '\n')
    f.write(str(N_y) + '\n')
    f.write(str(longitude_min) + '\n')
    f.write(str(longitude_max) + '\n')
    f.write(str(latitude_min) + '\n')
    f.write(str(latitude_max) + '\n')
    f.write('5\n')
    f.write(min_or_max + '\n')
    f.write(str(N) + '\n')
    for i in range(N):
        f.write(str(longitude_list[i]) + ' ' + str(latitude_list[i]) + ' ' + str(value_list[i]) + '\n')

    f.close()
    os.system('./find_extrema.exe')
    extrema_x = []
    extrema_y = []
    extrema_value = []
    with open(data_directory + 'ListOfExtrema.dat','r') as reader:
        for line in reader.readlines():
            s = line
            s_list = s.split(',')
            x = float(s_list[0])
            y = float(s_list[1])
            z = float(s_list[2].strip())
            if not filter_data:
                extrema_x.append(x)
                extrema_y.append(y)
                extrema_value.append(z)
            if filter_data:
                if min_or_max == 'max' and z > filter_value:
                    extrema_x.append(x)
                    extrema_y.append(y)
                    extrema_value.append(z)
                if min_or_max == 'min' and z < filter_value:
                    extrema_x.append(x)
                    extrema_y.append(y)
                    extrema_value.append(z)
            #
        #
    #

    return extrema_x, extrema_y, extrema_value
