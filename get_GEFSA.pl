# command to run curl

$curl="curl";

# suffix for inventory files

$inv='.idx';

$grb='';

$insecure='';

$windows='yes';

# set the form of the URL

$URL='https://nomads.ncep.noaa.gov/pub/data/nccf/com/gens/prod/gefs.$YYYY$MM$DD/$HH/atmos/pgrb2ap5/gep$member.t$HHz.pgrb2a.0p50.f$FHR3';

# get the commannd line arguments

$time = $ARGV[0];
$fhr=$ARGV[1];
$VARS=$ARGV[2];
$LEVS=$ARGV[3];
$MEMBER=$ARGV[4];

# extract the month, day, year, and hour of the analysis time

$YYYY = substr($time,0,4);
$MM = substr($time,4,2);
$DD = substr($time,6,2);
$HH = substr($time,8,2);

# store the variable in $var

$var = $VARS;

# put colons and parentheses around the variable name

$VARS = ":($VARS):";

# if levels is all replace with . otherwise put colons and parentheses around the variable name

$LEVS =~ tr/:_/| /;
if( $LEVS =~ m/ALL/ig ) { $LEVS = "."; }
else { $LEVS = ":($LEVS)" ; }

# replace $YYYY and ${YYYY} with the actual year in the URL

$URL =~ s/\$YYYY/$YYYY/g;
$URL =~ s/\$\{YYYY\}/$YYYY/g;

# replace $MM and ${MM} with the actual month in the URL

$URL =~ s/\$MM/$MM/g;
$URL =~ s/\$\{MM\}/$MM/g;

# replace $DD and ${DD} with the actual day in the URL

$URL =~ s/\$DD/$DD/g;
$URL =~ s/\$\{DD\}/$DD/g;

# replace $HH and ${HH} with the actual initial hour in the URL

$URL =~ s/\$HH/$HH/g;
$URL =~ s/\$\{HH\}/$HH/g;

# replace $storm with the actual storm name

$URL =~ s/\$member/$MEMBER/g;

# define a 3 digit string for the forecast hour

if ($fhr <= 9) {$fhr3="00$fhr";}
elsif ($fhr <= 99) {$fhr3="0$fhr";}
else {$fhr3=$fhr;}

# make a single digit forecast hour string a double digit string

if ($fhr <= 9) { $fhr="0$fhr"; }

# create a new URL string and replace $FHR3 and ${FHR3} with the 3 digit forecast hour and $FHR and ${FHR} with the 2 digit forecast hour

$url = $URL;
$url =~ s/\$FHR3/$fhr3/g;
$url =~ s/\$\{FHR3\}/$fhr3/g;
$url =~ s/\$FHR/$fhr/g;
$url =~ s/\$\{FHR\}/$fhr/g;

print "url = $url\n";

# store the part of $url after the last / in $file

$file = $url;
$file =~ s/^.*\///;
$file = "$file.$var";

print "file = $file\n";

# get the inventory file from the server and store it locally

$err = system("$curl $insecure -f -s $url$inv -o ./$file.tmp");

$err = $err >> 8;

if ($err) {
    print STDERR "error code=$err,  problem reading $url$inv\n";
    sleep(10);
    exit(8);
}

open (In, "./$file.tmp");

$n=0;
while (<In>) {
    chomp;
    $line[$n] = $_;
    s/^[^:]*://;
    s/:.*//;
    $start[$n] = $_;
    $n++;
}
close(In);
if ($n == 0) {
    print STDERR "Problem reading file $url$inv\n";
    sleep(10);
    exit(8);
}

$lastnum = $start[$n-1];
for ($i = 0; $i < $n; $i++) {
    $num = $start[$i];
    if ($num < $lastnum) {
	$j = $i + 1;
	while ($start[$j] == $num) { $j++; }
	$last[$i] = $start[$j] - 1;
    }
    else {      
	$last[$i] = '';
    }
}


$range = '';
$lastfrom = '';
$lastto = '-100';
for ($i = 0; $i < $n; $i++) {
    $_ = $line[$i];
    if (/$LEVS/i && /$VARS/i) {
	$from=$start[$i];
	$to=$last[$i];
	
	if ($lastto + 1 == $from) {
            $lastto = $to;
	}
	elsif ($lastto ne $to) {
            if ($lastfrom ne '') {
		if ($range eq '') { $range = "$lastfrom-$lastto"; }
		else { $range = "$range,$lastfrom-$lastto"; }
            }
            $lastfrom = $from;
            $lastto = $to;
        }
    }
}
if ($lastfrom ne '') {
    if ($range eq '') { $range="$lastfrom-$lastto"; }
    else { $range="$range,$lastfrom-$lastto"; }
}

if ($range ne '') {
    $err = system("$curl $insecure -f -v -s -r \"$range\" $url$grb -o ./$file.tmp");
    $err = $err >> 8;
    if ($err != 0) {
	print STDERR "error in getting file $err $url$grb\n";
	sleep(20);
	exit $err;
    }
    rename "./$file.tmp", "./$file";
}
else {
    print "no matches (no download) for $file\n";
}
print "\n\nfinished download\n\n";
exit(0);
