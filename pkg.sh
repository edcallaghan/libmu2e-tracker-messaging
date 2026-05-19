#!/bin/bash
# Ed Callaghan
# All-in-one to compile and push into package repository
# October 2025

exit_on_error(){
  msg="${1}"
  echo "${this} error: ${msg}" >&2
  exit 1
}
this="$(basename ${0})"

print_usage(){
  echo "usage: ${this} major minor patch"
  exit 2
}

project='libmu2e-tracker-messaging'
commit=$(git rev-parse HEAD)

if ! test ${#} -eq 3; then
  print_usage
fi

source /etc/os-release
codename="${VERSION_CODENAME}"

major="${1}"
minor="${2}"
patch="${3}"
version="${major}.${minor}.${patch}"
vstring="v${major}_${minor}_${patch}"
label="${project}_${codename}_${vstring}"

tld="${PWD}/deb"
template="${tld}/control-template"
wd="${tld}/${label}"
control="${wd}/DEBIAN"
include="${wd}/usr/include"
lib="${wd}/usr/lib"
etc="${wd}/etc/${project}"
deb="${wd}/deb"
python="${lib}/python3/dist-packages/MessagingConnection"
postinst="${tld}/postinst"
if test -d "${wd}"; then
  exit_on_error "target directory ${wd} already exists"
fi

mkdir -p "${wd}"        || exit_on_error "failed to make target directory"
mkdir -p "${control}"   || exit_on_error "failed to make control subdirectory"
mkdir -p "${include}"   || exit_on_error "failed to make include subdirectory"
mkdir -p "${lib}"       || exit_on_error "failed to make lib subdirectory"
mkdir -p "${etc}"       || exit_on_error "failed to make etc subdirectory"
mkdir -p "${python}"    || exit_on_error "failed to make python subdirectory"

library="${project}.so"
header="Messages.h"
module='MessagingConnection.py'
nodule='MessagingProtocol.py'
make || exit_on_error "compilation failed"
rsync ${library} ${lib}         || exit_on_error "failed to copy shared library"
rsync ${header} ${include}      || exit_on_error "failed to copy header file"
rsync ${module} ${python}       || exit_on_error "failed to copy python module"
rsync ${nodule} ${python}       || exit_on_error "failed to copy python module"
rsync ${postinst} ${control}    || exit_on_error "failed to copy postinstall script"
echo ${commit} >"${etc}/commit" || exit_on_error "failed to cache commit hash"
sed "s,%%VERSION%%,${version}," "${template}" >"${control}/control" \
  || exit_on_error "failed to write control file"
dpkg-deb --build "${wd}" || exit_on_error "failed to build package"
