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

major="${1}"
minor="${2}"
patch="${3}"
version="${major}.${minor}.${patch}"
vstring="v${major}_${minor}_${patch}"
label="${project}_${vstring}"

tld="${PWD}/deb"
template="${tld}/control-template"
wd="${tld}/${label}"
control="${wd}/DEBIAN"
include="${wd}/usr/include"
lib="${wd}/usr/lib"
etc="${wd}/etc/${project}"
deb="${wd}.deb"
if test -d "${wd}"; then
  exit_on_error "target directory ${wd} already exists"
fi

mkdir -p "${wd}" || exit_on_error "failed to make target directory"
mkdir -p "${control}"
mkdir -p "${include}"
mkdir -p "${lib}"
mkdir -p "${etc}"

library="${project}.so"
header="Messages.h"
make || exit_on_error "compilation failed"
rsync ${library} ${lib}         || exit_on_error "failed to copy shared library"
rsync ${header} ${include}      || exit_on_error "failed to copy command header"
echo ${commit} >"${etc}/commit" || exit_on_error "failed to cache commit hash"
sed "s,%%VERSION%%,${version}," "${template}" >"${control}/control" \
  || exit_on_error "failed to write control file"
dpkg-deb --build "${wd}" || exit_on_error "failed to build package"
