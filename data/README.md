# Data provenance

## Rentals

H. Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The attribution applies to the daily data. From day.csv retain dteday and cnt, rename them date and rentals, and remove other fields. The unit is completed daily rentals, which can reflect available supply. The 731 dates total 3,292,679 rentals. tools/bikes.py downloads the public release, checks the source archive and writes the derived series. The original data contain no simulated delays.

Keep the original snapshot when regenerating results. Run the procedures in the repository README in a separate copy.
