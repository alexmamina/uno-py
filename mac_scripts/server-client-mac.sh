cd
cd Downloads/uno-py-master

./start-server-mac.sh $1 $2 &

python3.12 -m client
