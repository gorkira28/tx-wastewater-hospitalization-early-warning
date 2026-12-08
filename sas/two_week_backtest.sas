/* Run as a standalone SAS Studio program. Use the folder holding the weekly CSV. */
%let input_dir=REPLACE_WITH_SERVER_FOLDER;
%let output_dir=&input_dir;
filename weekly "&input_dir/analytic_weekly.csv";
data work.weekly;
    infile weekly dsd dlm=',' firstobs=2 truncover lrecl=32767;
    input week_ending :yymmdd10. wastewater :best32. sites :best32.
          population :best32. admissions :best32.;
    if nmiss(week_ending,wastewater,sites,admissions) or
       weekday(week_ending) ne 7 or sites < 1 or
       int(sites) ne sites or admissions < 0 then do;
        putlog 'ERROR: Invalid weekly observation.' _n_=;
        abort cancel;
    end;
run;
proc sort data=work.weekly nodupkey dupout=work.duplicates;
    by week_ending;
run;
data _null_;
    if 0 then set work.duplicates nobs=duplicates;
    if duplicates then do;
        putlog 'ERROR: Duplicate weekly dates.';
        abort cancel;
    end;
    stop;
run;
data work.thresholds;
    do minimum_sites=5,10;
        output;
    end;
run;
proc sql;
    create table work.pairs as
    select t.minimum_sites,w.week_ending as origin,h.week_ending as target_week,
           w.admissions,w.wastewater,h.admissions as actual
    from work.weekly w inner join work.thresholds t on w.sites>=t.minimum_sites
    inner join work.weekly h on h.week_ending=w.week_ending+14;

    create table work.scored_origins as
    select a.minimum_sites,a.origin,count(b.origin) as n_train,
           max(b.target_week) as train_through
    from work.pairs a inner join work.pairs b
      on a.minimum_sites=b.minimum_sites and b.target_week<=a.origin
    group by a.minimum_sites,a.origin
    having calculated n_train>=12
    order by a.minimum_sites,a.origin;

    create table work.training as
    select a.minimum_sites,a.origin,b.admissions,b.wastewater,b.actual
    from work.scored_origins a inner join work.pairs b
      on a.minimum_sites=b.minimum_sites and b.target_week<=a.origin
    order by a.minimum_sites,a.origin,b.origin;
quit;
proc reg data=work.training outest=work.hospital_fit noprint;
    by minimum_sites origin;
    model actual=admissions;
quit;
proc reg data=work.training outest=work.combined_fit noprint;
    by minimum_sites origin;
    model actual=admissions wastewater;
quit;
proc sql;
    create table work.estimates as
    select a.minimum_sites,a.origin format=yymmdd10.,
           p.target_week format=yymmdd10.,a.n_train,a.train_through format=yymmdd10.,
           p.actual,p.admissions as persistence,
           case when nmiss(h.intercept,h.admissions)=0
                then max(0,h.intercept+h.admissions*p.admissions) end as admissions_only,
           case when nmiss(c.intercept,c.admissions,c.wastewater)=0
                then max(0,c.intercept+c.admissions*p.admissions+c.wastewater*p.wastewater)
                end as admissions_plus_wastewater
    from work.scored_origins a inner join work.pairs p
      on a.minimum_sites=p.minimum_sites and a.origin=p.origin
    inner join work.hospital_fit h
      on a.minimum_sites=h.minimum_sites and a.origin=h.origin and h._type_='PARMS'
    inner join work.combined_fit c
      on a.minimum_sites=c.minimum_sites and a.origin=c.origin and c._type_='PARMS'
    order by a.minimum_sites,a.origin;
quit;
data _null_;
    merge work.scored_origins(in=expected) work.estimates(in=scored);
    by minimum_sites origin;
    if expected ne scored or nmiss(admissions_only,admissions_plus_wastewater) then do;
        putlog 'ERROR: Missing estimate or regression coefficient.' origin= minimum_sites=;
        abort cancel;
    end;
run;
proc print data=work.estimates noobs;
run;
proc export data=work.estimates outfile="&output_dir/sas_two_week_estimates.csv"
    dbms=csv replace;
run;
