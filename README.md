# hall sensor testing

### commands
```
# print the log
mpremote cat log.csv

# copy the log to this folder
mpremote cp :log.csv log.csv

# delete the log on the board
mpremote rm :log.csv

# load a program onto the board (runs on power up)
mpremote cp log_temp.py :main.py

# run a program once without saving it to the board
mpremote run read_field.py

# see what files are on the board
mpremote ls
```