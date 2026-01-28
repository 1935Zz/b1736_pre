program find_extrema

  ! To compile this program with gfortran:

  ! gfortran find_extrema.F90 -O3 -Wall -ffree-line-length-512 -o find_extrema.exe

  implicit none

  integer :: i, j, k, iii, jjj, N_x, N_y, smooth_radius, q, N_unsmoothed, counter
  character(len=10):: min_or_max
  double precision :: x_min, x_max, y_min, y_max, dx, dy, x, y, z_smoothed, central_value
  logical :: found_value, is_extrema


  double precision, allocatable :: raw_matrix(:,:)
  double precision, allocatable :: smoothed_matrix(:,:)
  logical, allocatable :: found_value_matrix(:,:)
  double precision, allocatable :: x_list(:)
  double precision, allocatable :: y_list(:)
  double precision, allocatable :: z_list(:)

  ! read in data

  open(unit = 200,file = '/home/15129/MyAIJob/May212025/Data/DataToAnalyze.dat', status = 'OLD')

  ! number of grid points in 2D grid

  read(200,*) N_x

  read(200,*) N_y

  ! range of x and y coordinates in 2D grid

  read(200,*) x_min

  read(200,*) x_max

  read(200,*) y_min

  read(200,*) y_max

  ! smoothing radius

  read(200,*) smooth_radius

  ! which extrema to find

  read(200,*) min_or_max

  ! total number of data points in unsmoothed list

  read(200,*) N_unsmoothed

  ! allocate arrays to hold x and y coordinates and values (z) of the unsmoothed variables
  allocate(x_list(N_unsmoothed))
  allocate(y_list(N_unsmoothed))
  allocate(z_list(N_unsmoothed))

  do q = 1, N_unsmoothed
     read(200,*) x_list(q), y_list(q), z_list(q)
  end do

  close(200)

  ! allocate arrays to hold x and y coordinates and values (z) of the gridded smoothed and unsmoothed variables
  allocate(raw_matrix(N_x, N_y))
  allocate(smoothed_matrix(N_x, N_y))
  allocate(found_value_matrix(N_x, N_y))
  found_value_matrix = .false.

  ! map the 1D lists to a 2D grid
  dx = (x_max - x_min) / real(N_x)
  dy = (y_max - y_min) / real(N_y)

  do q = 1, N_unsmoothed
     x = x_list(q)
     y = y_list(q)
     iii = floor((x - x_min) / dx) + 1
     jjj = floor((y - y_min) / dy) + 1
     if(iii.ge.1.and.iii.le.N_x.and.jjj.ge.1.and.jjj.le.N_y) then
        raw_matrix(iii,jjj) = z_list(q)
        found_value_matrix(iii,jjj) = .true.
     end if
  end do

  do i = 1, N_x
     do j = 1, N_y
        if(.not.found_value_matrix(i,j)) then
           found_value = .false.
           do k = 1, 10
              do iii = i - k, i + k
                 do jjj = j - k, j + k
                    if(iii.ge.1.and.iii.le.N_x.and.jjj.ge.1.and.jjj.le.N_y) then
                       if(found_value_matrix(iii,jjj)) then
                          found_value_matrix(i,j) = .true.
                          raw_matrix(i,j) = raw_matrix(iii,jjj)
                          found_value = .true.
                          exit
                       end if
                    end if
                 end do
                 if(found_value) exit
              end do
              if(found_value) exit
           end do
        end if
     end do
  end do

  ! smooth the 2D grid
  do i = 1, N_x
     do j = 1, N_y
        z_smoothed = 0.0
        counter = 0
        do iii = i - smooth_radius, i + smooth_radius
           do jjj = j - smooth_radius, j + smooth_radius
              if(iii.ge.1.and.iii.le.N_x.and.jjj.ge.1.and.jjj.le.N_y) then
                 z_smoothed = z_smoothed + raw_matrix(iii,jjj)
                 counter = counter + 1
              end if
           end do
        end do
        smoothed_matrix(i,j) = z_smoothed / real(counter)
     end do
  end do

  ! find the extrema
  open(unit = 402,file = '/home/15129/MyAIJob/May212025/Data/ListOfExtrema.dat', status = 'REPLACE')
  do i = 1, N_x
     do j = 1, N_y
        central_value = smoothed_matrix(i,j)
        is_extrema = .true.
        do iii = i - 1, i + 1
           do jjj = j - 1, j + 1
              if(iii.ge.1.and.iii.le.N_x.and.jjj.ge.1.and.jjj.le.N_y) then
                 if(.not.(iii.eq.i.and.jjj.eq.j)) then
                    if(trim(min_or_max).eq.'min') then
                       if(smoothed_matrix(iii,jjj).lt.central_value) is_extrema = .false. 
                    else
                       if(smoothed_matrix(iii,jjj).gt.central_value) is_extrema = .false. 
                    end if
                 end if
              end if
           end do
        end do
        if(is_extrema) then
           write(402,*) x_min + (i - 0.5) * dx,',',y_min + (j - 0.5) * dy,',', raw_matrix(i,j)
        end if
     end do
  end do
  close(402)

  deallocate(raw_matrix)
  deallocate(smoothed_matrix)
  deallocate(found_value_matrix)
  deallocate(x_list)
  deallocate(y_list)
  deallocate(z_list)
  
end program find_extrema
