include $(TOPDIR)/rules.mk
include ../version.mk
PKG_NAME:=luci-app-rtp2httpd
PKG_LICENSE:=GPL-2.0-or-later
include $(INCLUDE_DIR)/package.mk

define Package/luci-app-rtp2httpd
  SECTION:=luci
  CATEGORY:=LuCI
  TITLE:=LuCI interface for rtp2httpd
  PKGARCH:=all
  DEPENDS:=+luci-base +rtp2httpd
endef

define Build/Compile
endef

define Package/luci-app-rtp2httpd/install
	$(INSTALL_DIR) $(1)/www
	$(CP) ../source/openwrt-support/luci-app-rtp2httpd/htdocs/. $(1)/www/
	$(CP) ../source/openwrt-support/luci-app-rtp2httpd/root/. $(1)/
endef
$(eval $(call BuildPackage,luci-app-rtp2httpd))
