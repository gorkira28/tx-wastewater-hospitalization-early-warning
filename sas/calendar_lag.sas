/* SAS Studio: point this at the server folder containing analytic_weekly.csv. */
%let input_dir=REPLACE_WITH_SERVER_FOLDER;
%let output_dir=&input_dir;

filename weekly "&input_dir/analytic_weekly.csv";
data work.weekly;
    infile weekly dsd dlm=',' firstobs=2 truncover lrecl=32767;
    input week_ending :yymmdd10. wastewater :best32. sites :best32.
          population :best32. admissions :best32.;
    format week_ending yymmdd10.;
    if missing(week_ending) or weekday(week_ending) ne 7 or
       nmiss(wastewater, sites, admissions) or sites < 1 or
       sites ne int(sites) or admissions < 0 then do;
        putlog "ERROR: Invalid weekly observation " _n_= week_ending=;
        abort cancel;
    end;
    keep week_ending wastewater sites admissions;
run;

proc sql noprint;
    select count(*), count(distinct week_ending)
      into :rows trimmed, :weeks trimmed from work.weekly;
quit;
%macro validate;
    %if &rows < 20 or &rows ne &weeks %then %do;
        %put ERROR: Expected at least 20 observations and unique dates.;
        %abort cancel;
    %end;
%mend;
%validate

data work.design;
    length series $8;
    series='level';
    do minimum_sites=5, 10, 15, 20;
        do lag_weeks=-3 to 4;
            output;
        end;
    end;
    series='change';
    minimum_sites=0;
    do lag_weeks=-3 to 4;
        output;
    end;
    series='matched';
    do minimum_sites=5, 10, 15, 20;
        do lag_weeks=0, 2;
            output;
        end;
    end;
run;

/* Join on dates so missing weeks cannot shorten the calendar interval. */
proc sql;
    create table work.changes as
    select a.week_ending, a.wastewater-b.wastewater as wastewater,
           a.admissions-b.admissions as admissions
    from work.weekly a inner join work.weekly b
      on b.week_ending=a.week_ending-7;

    create table work.available as
    select 'level' as series length=8, d.minimum_sites, d.lag_weeks,
           w.wastewater, h.admissions
    from work.weekly w inner join work.design d
      on d.series='level' and w.sites >= d.minimum_sites
    inner join work.weekly h on h.week_ending=w.week_ending+7*d.lag_weeks
    union all
    select 'change', 0, d.lag_weeks, w.wastewater, h.admissions
    from work.changes w inner join work.design d on d.series='change'
    inner join work.changes h on h.week_ending=w.week_ending+7*d.lag_weeks
    union all
    select 'matched', d.minimum_sites, d.lag_weeks, w.wastewater,
           case when d.lag_weeks=0 then w.admissions else h.admissions end
    from work.weekly w inner join work.design d
      on d.series='matched' and w.sites >= d.minimum_sites
    inner join work.weekly h on h.week_ending=w.week_ending+14;

    create table work.counts as
    select series, minimum_sites, lag_weeks, count(*) as n_weeks
    from work.available group by series, minimum_sites, lag_weeks;
quit;

proc sort data=work.available;
    by series minimum_sites lag_weeks;
run;
proc corr data=work.available pearson noprint outp=work.correlations;
    by series minimum_sites lag_weeks;
    var wastewater admissions;
run;

proc sql;
    create table work.results as
    select d.series, d.minimum_sites, d.lag_weeks,
           coalesce(n.n_weeks,0) as n_weeks,
           case when n.n_weeks >= 3 then c.admissions else . end as pearson_r
    from work.design d
    left join work.counts n
      on d.series=n.series and d.minimum_sites=n.minimum_sites and d.lag_weeks=n.lag_weeks
    left join work.correlations c
      on d.series=c.series and d.minimum_sites=c.minimum_sites and d.lag_weeks=c.lag_weeks
         and c._type_='CORR' and upcase(c._name_)='WASTEWATER'
    order by d.series, d.minimum_sites, d.lag_weeks;
quit;

title "Calendar-aligned Texas wastewater correlations";
proc print data=work.results noobs;
    format pearson_r 10.6;
run;
title;
proc export data=work.results outfile="&output_dir/sas_calendar_lags.csv"
    dbms=csv replace;
run;
