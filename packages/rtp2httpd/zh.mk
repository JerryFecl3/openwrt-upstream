include $(TOPDIR)/rules.mk
include ../version.mk
PKG_NAME:=luci-i18n-rtp2httpd-zh-cn
PKG_LICENSE:=GPL-2.0-or-later
include $(INCLUDE_DIR)/package.mk

define Package/luci-i18n-rtp2httpd-zh-cn
  SECTION:=luci
  CATEGORY:=LuCI
  TITLE:=Simplified Chinese translation of rtp2httpd
  PKGARCH:=all
  DEPENDS:=+luci-app-rtp2httpd
endef

define Build/Compile
endef

define Package/luci-i18n-rtp2httpd-zh-cn/install
	$(INSTALL_DIR) $(1)/usr/lib/lua/luci/i18n $(1)/etc/uci-defaults
	$(INSTALL_DATA) ./rtp2httpd.zh-cn.lmo $(1)/usr/lib/lua/luci/i18n/
	echo "uci set luci.languages.zh_cn='简体中文 (Simplified Chinese)'; uci commit luci" > $(1)/etc/uci-defaults/luci-i18n-rtp2httpd-zh-cn
endef
$(eval $(call BuildPackage,luci-i18n-rtp2httpd-zh-cn))
