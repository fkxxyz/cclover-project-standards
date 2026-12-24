# shop/ghost.py is only mentioned here
python3 "shop/from_sh.py" --now
python3 "$here/led_name.py"
python3 ${root}/shop/led_braced.py
python3 "$(dirname "$0")/../shop/led_sub.py"
python3 "$(cd "$(dirname "$0")" && pwd -P)"/../shop/led_nested.py
