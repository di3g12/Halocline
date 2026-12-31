# sourced by install.sh, update.sh and uninstall.sh
# copy_dir FOLDER DEST: copy the real files, even when the folder or a file in it is a link
copy_dir() {
  mkdir -p "$2"
  cp -a "$1/." "$2/"
  local l from
  while IFS= read -r -d '' l; do
    from="$1/${l#"$2/"}"
    [ -e "$from" ] || continue   # a broken link has nothing to copy
    rm "$l"
    cp -RL --preserve=mode,timestamps "$from" "$l"
  done < <(find "$2" -type l -print0)
}
