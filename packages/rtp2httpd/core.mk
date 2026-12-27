# Independent SDK recipe for the unchanged, verified source tree.
include $(TOPDIR)/rules.mk
include ../version.mk
PKG_NAME:=rtp2httpd
PKG_LICENSE:=GPL-2.0-or-later
PKG_LICENSE_FILES:=LICENSE
PKG_FIXUP:=cmake
export RELEASE_VERSION:=$(PKG_VERSION)
include $(INCLUDE_DIR)/package.mk
include $(INCLUDE_DIR)/cmake.mk

define Package/rtp2httpd
  SECTION:=net
  CATEGORY:=Network
  TITLE:=Multicast RTP/RTSP to HTTP converter
  URL:=https://github.com/stackia/rtp2httpd
endef

define Build/Prepare
	$(INSTALL_DIR) $(PKG_BUILD_DIR)
	$(CP) ../source/. $(PKG_BUILD_DIR)/
endef

CMAKE_OPTIONS += -DENABLE_AGGRESSIVE_OPT=ON

define Package/rtp2httpd/conffiles
/etc/config/rtp2httpd
/etc/rtp2httpd.conf
endef

define Package/rtp2httpd/install
	$(INSTALL_DIR) $(1)/etc/init.d $(1)/etc/config $(1)/usr/bin $(1)/usr/share/doc/rtp2httpd
	$(INSTALL_CONF) ../source/openwrt-support/rtp2httpd/files/rtp2httpd.conf $(1)/etc/config/rtp2httpd
	$(INSTALL_CONF) ../source/rtp2httpd.conf $(1)/etc/rtp2httpd.conf
	$(INSTALL_BIN) ../source/openwrt-support/rtp2httpd/files/rtp2httpd.init $(1)/etc/init.d/rtp2httpd
	$(INSTALL_BIN) $(PKG_INSTALL_DIR)/usr/bin/rtp2httpd $(1)/usr/bin
	$(INSTALL_DATA) ../source/LICENSE ../source/AUTHORS ./THIRD_PARTY_NOTICES $(1)/usr/share/doc/rtp2httpd/
endef

$(eval $(call BuildPackage,rtp2httpd))
