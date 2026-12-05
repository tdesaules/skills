SUMMARY = "Example persistent Pantavisor sensor service"
LICENSE = "GPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/GPL-3.0-or-later;md5=1c76c4cc354acaac30ed4d5eefea7245"
FILESEXTRAPATHS:prepend := "${SENSOR_REPO_ROOT}/services:"
SRC_URI = "file://sensor-init"
S = "${WORKDIR}"
RDEPENDS:${PN} += "busybox"
do_install() {
    install -d ${D}${libexecdir}/pantavisor ${D}/data
    install -m 0755 ${WORKDIR}/sensor-init ${D}${libexecdir}/pantavisor/sensor-init
}
FILES:${PN} += "/data"
