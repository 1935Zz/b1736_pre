import os

import numpy as np

import matplotlib.pyplot as plt

from mpl_toolkits.basemap import Basemap

import sys

from cyclone_finder import get_tracks_all_members, convert_wind_to_category

def convert_category_to_color(category):

    if category == 5:

        return 'white'

    elif category == 4:

        return 'magenta'

    elif category == 3:

        return 'red'

    elif category == 2:

        return 'orange'

    elif category == 1:

        return 'yellow'

    elif category == 0:

        return 'lime'

    elif category == -1:

        return 'cyan'

    else:

        return 'black'

#

def make_one_tropical_cyclone_track_plot(region_name, year, month, day, initial_hour, hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, plot_directory, data_directory):

    if hour_max < 10:

        hours = '00' + str(hour_max)

    elif hour_max < 100:

        hours = '0' + str(hour_max)

    else:

        hours = str(hour_max)

        

    outfile_name = plot_directory + 'GEFS_tracks_' + region_name + '_' + year + '_' + month + '_' + day + '_' + initial_hour + '_'  + str(hour_min) + '_' + hours + '.png'

    linewidth_map = 1

    track_matrix = get_tracks_all_members(region_name, year, month, day, initial_hour, hour_min, hour_max, hour_step, latitude_min, latitude_max, longitude_min, longitude_max, plot_directory, data_directory)

    lat_over_lon = (latitude_max - latitude_min) / (longitude_max - longitude_min)

    figsize_x = 20.0

    figsize_y = figsize_x * lat_over_lon + 1.0

    # create figure and axes objects

    fig, ax = plt.subplots(figsize=(figsize_x, figsize_y))

    # create basemap object

    m = Basemap(projection = 'cyl', llcrnrlon = longitude_min, llcrnrlat = latitude_min, urcrnrlon = longitude_max, urcrnrlat = latitude_max, resolution='h')

    # draw the map

    m.drawmapboundary(fill_color = (0,0,0.3))

    m.drawcountries(linewidth=linewidth_map, linestyle='solid', color='black', antialiased=True, ax=ax, zorder=5)

    try:

        m.drawcoastlines(linewidth=linewidth_map, linestyle='solid', color='black', antialiased=True, ax=ax, zorder=5)

    except:
        
        pass

    #

    m.drawstates(linewidth=linewidth_map, linestyle='solid', color='black', antialiased=True, ax=ax, zorder=5)

    m.fillcontinents(color=(0.545098, 0.270588, 0.0745098),lake_color=(0,0,0.3))

    # set the map limits
    
    ax.set_xlim(left=longitude_min + 1.0)
    
    ax.set_xlim(right=longitude_max - 1.0)
    
    ax.set_ylim(bottom=latitude_min + 1.0)
    
    ax.set_ylim(top=latitude_max - 1.0)

    for i in range(len(track_matrix)):

        for j in range(len(track_matrix[i])):

            xxx = track_matrix[i][j].longitudes
            yyy = track_matrix[i][j].latitudes
            wind_list = track_matrix[i][j].winds

            for k in range(len(xxx)-1):

                x1 = xxx[k]
                x2 = xxx[k+1]

                y1 = yyy[k]
                y2 = yyy[k+1]

                wind = max([wind_list[k],wind_list[k+1]])

                category = convert_wind_to_category(wind)

                if category > -2:

                    color = convert_category_to_color(category)

                    plt.plot([x1,x2], [y1,y2], color = color, linewidth = 3, zorder = category + 2)

    title = 'Cyclone Tracks from the ' + month + '/' + day + '/' + year + ' ' + initial_hour + 'Z GEFS\nHours ' + str(hour_min) + ' to ' + str(hour_max)

    xmin = longitude_min + 1.0

    xmax = longitude_max - 1.0

    ymin = latitude_min + 1.0

    ymax = latitude_max - 1.0

    delta_X = xmax - xmin

    delta_Y = ymax - ymin

    dy = 0.03 * delta_Y

    dx = 0.11 * delta_X

    H_L_font = 40

    plt.text(xmin + 0.1 * dx,ymin + dy,'Category:',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='tan', zorder=16).set_clip_on(True)

    plt.text(xmin + 2 * dx,ymin + dy,'TD',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='cyan', zorder=16).set_clip_on(True)

    plt.text(xmin + 3 * dx,ymin + dy,'TS',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='lime', zorder=16).set_clip_on(True)

    plt.text(xmin + 4 * dx,ymin + dy,'1',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='yellow', zorder=16).set_clip_on(True)

    plt.text(xmin + 5 * dx,ymin + dy,'2',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='orange', zorder=16).set_clip_on(True)

    plt.text(xmin + 6 * dx,ymin + dy,'3',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='red', zorder=16).set_clip_on(True)

    plt.text(xmin + 7 * dx,ymin + dy,'4',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='magenta', zorder=16).set_clip_on(True)

    plt.text(xmin + 8 * dx,ymin + dy,'5',fontsize=H_L_font,fontweight='bold', ha='left',va='center',color='white', zorder=16).set_clip_on(True)

    plt.title(title, fontsize=25)

    plt.savefig(outfile_name, bbox_inches = 'tight',pad_inches = 0)

    plt.close('all')

#
