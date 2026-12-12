# Maintainer: cyberhatc <userattest000013@gmail.com>
pkgname=logdoctor-linux
pkgver=0.1.0
pkgrel=1
pkgdesc="Run one command. Get the cause, the proof, and a safe fix for your broken Linux."
arch=('any')
url="https://github.com/cyberhatc/logdoctor"
license=('MIT')
depends=('python>=3.11' 'python-typer' 'python-rich' 'python-pyyaml')
makedepends=('python-hatchling' 'python-build' 'python-installer')
source=("https://github.com/cyberhatc/logdoctor/archive/refs/tags/v${pkgver}.tar.gz")
sha256sums=('SKIP')

build() {
  cd "logdoctor-${pkgver}"
  python -m build --wheel --no-isolation
}

package() {
  cd "logdoctor-${pkgver}"
  python -m installer --destdir="$pkgdir" dist/*.whl
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
