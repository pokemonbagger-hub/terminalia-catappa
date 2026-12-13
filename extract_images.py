#!/usr/bin/env python3
"""Split the Base64 images out of index.html.

Put this script next to your ORIGINAL index.html and run:
    python extract_images.py
Everything is written to a new folder called "site". The original is not changed.
Needs Python 3.6+, no extra packages.
"""
import base64
import hashlib
import re
import sys
from pathlib import Path

# SHA-256 of each image -> filename
NAMES = {
    "b8053d4a2abd1e84265d272d4a5f61a4a6290bba99935896edb097c622d87dc9":
        "hero-aquarium.webp",
    "c10e618760d89af860906c4387ae3d80e2ddce930e3bcc7bee1492a9ebf551cf":
        "catappa-leaves.webp",
    "3873dd85bbdba3f01c050371f2fda2c7edd48069eaf8736ed7a42dd98f8907dd":
        "product-tea-bags.webp",
    "dbf458e007675dfbfe8a48cae8b7fb656efd0f25a842a973e779974631cc5b1f":
        "tea-bags-10-pack.webp",
    "127e060557efb73adc5c3fe93f26d5c04e657d2091b24c20db51478b7add59c2":
        "product-leaf-powder.webp",
    "7e896908b50f73c782e1c45b2c2a5152156c11111f67341eb2bbc32127de4914":
        "product-blackwater.webp",
    "ee0d0a08ab30f620017dacf8e646b16e6c2869d14d48d010c5f8de7dc98e5dc9":
        "blog-leaf-litter.webp",
    "593700d7d4d2c896b9b3cc243538e1d7fc4187501ad90125698b8ad2177c9a8e":
        "product-whole-leaves.webp",
    "c884ab01383954c1ad17d194415adf0e195b0a1de882db3d8a65b06086c176d5":
        "fish-finder-background.webp",
    "d7b73d65add4122c7732c32cc4352bba9f0be961ffc0daf26199846c55a228e1":
        "guide-blackwater-aquascape.webp",
    "6884bd1cdfd4fbb03183235a316f4574cd187eac85d5e80e4b51c80052f24fa4":
        "fish-betta.webp",
    "672dfbef04707523a1e84c80b75eddad8bbd9b85aa3b015aabea2aaedac660bc":
        "fish-tetra-neon.webp",
    "b4754f4450649d6be417b5c094da756ac069173ba92e06221a837a1e0604c27e":
        "fish-discus.webp",
    "58e3c10185efdd80d266b0c743511e42aa29899bf94ef2bf097cbd19a9352142":
        "fish-shrimp-cherry.webp",
    "9c00abdf3ac83b901b598d9407df5dca93abdb384980b5511fb998ebdbba5171":
        "fish-gourami.webp",
    "8d9e2a5c8f82bbc18e1ce0c8a13fe5ccd7f98f30025cd956edb0d594204c0d0b":
        "fish-tetra-congo.webp",
    "c46984e098b614e938357de4c74ca1a58013777cfc0005f0bfa7136b503cde59":
        "fish-rasbora.webp",
    "db37384b7b21bb46e58541fe602e8c3910ab643ef7cece9ae064ca62ab61dca3":
        "fish-pencilfish.webp",
    "05a99370fc5d85cc3e78993b26d7b7ccbacba858949e37ed2bc51357ad62f9be":
        "fish-guppy.webp",
    "8514cb126b56682ddd5b5d3f7d350c41dba08b9beace7cc75621c1bf40cd238d":
        "fish-angelfish.webp",
    "be0a38cf7bd45394e0d02095d4d751ca472a0a6b4d364b84ee982e77ca9f4b8d":
        "fish-apistogramma.webp",
    "835f595760eba60176a31d1f5daeb7226812837c16f1a7d30a87980b3ad1398c":
        "fish-ram-cichlid.webp",
    "6c06410a43abdec2a901e1b9a241c389b8f38c0d76b8ee86a6c07e3b0848e09d":
        "fish-kribensis.webp",
    "a214f9581bfc4710fcdeb6677a5a0658b3a8ca7ec0c5644235aa5c34e00372c3":
        "fish-channa.webp",
    "ba64aa08f6439d23e26e0f7b5a0f885331d84871161669bee8508cbad2fa6733":
        "fish-corydoras.webp",
    "034b303e64725a10c1c3c19785af9d94d103a3d0d9e8576db21520f7a654057e":
        "fish-pleco.webp",
    "b81ae9bd6d51e10809880573d649d2e0240401d1d07ba42e9031bebbe1256b48":
        "fish-kuhli-loach.webp",
    "74e56e64b02f2912c5b555b39b4b5ac96ce154e45e591c5b05d66a8239c81fa1":
        "fish-otocinclus.webp",
    "420e62b66aa04cf4cb6aea802118b71bb1e48ee8e060fb74ab28d958244ab04c":
        "fish-killifish.webp",
    "5326e181c3890217c560d7a694d6a7516135dfc3849fdc398855ee20bbb76e7e":
        "tea-bags-info.webp",
    "b3818c93fda273a8bf1430851da106fcdbda876f98368c57d6fda6d4b4e28dec":
        "slide-powder-1-cover.webp",
    "16485ac29c5fb72a4d5908f944b859b4bf2cefde05985a494cd7ae73898a5cca":
        "slide-powder-2-benefits.webp",
    "883949f86a4044e8e90bc4d0190326451ef5d80456d833ea5a92680b5b003a41":
        "slide-powder-3-how-to-use.webp",
    "479242d9dc634b09eaf09c496cf2245e16c9e796ed9ba417fd465590eaa69272":
        "slide-powder-4-tank-mates.webp",
    "82fb4c469adf16d85eb9e31c36c9f0986978d44d45c81746784d7b796af109a3":
        "slide-powder-5-comparison.webp",
    "c1876162ea6598f0289f9633c876da56843547d392ef7f09c4ebad5efecc1edb":
        "slide-powder-6-closeup.webp",
    "2f93c8aa091598331b2da0e13c499d35a7bfa3c60d2eca4c5f735ef0a72167f3":
        "slide-powder-7-order.webp",
    "5456549f46650e3d5c6dd391bcb2e0dae3a0d0ee9d5a23b0cbb19ac1a272e81f":
        "slide-leaves-1-cover.webp",
    "b229c971034c0ac90353c73f38cb83c86026fc1a3e9ec0a23178ebedb9710a4a":
        "slide-leaves-2-benefits.webp",
    "876e4b7efb7d43df560bb9341745be15402a23b5d478c8d06aaa5c8ed51e417b":
        "slide-leaves-3-how-to-use.webp",
    "910ba0e5fbfa05a5d9d613c9d2d9989d3729c73a8d5e9f4d6e2facb57d3f90b7":
        "slide-leaves-4-tank-mates.webp",
    "252da2f1a3813f400f84d463bd9908d0fe6e894e04a169ea61be6972c3db58ac":
        "slide-leaves-5-timeline.webp",
    "27d57494c56298913e84c8f343b5ff0c86f22cda97a037e2868e4b943ac9123b":
        "slide-leaves-6-natural-look.webp",
    "d0923a0b543f3d51db8fe63019060e6ce6c539b93a6e1bebbf5a43ad9cb41d5c":
        "slide-leaves-7-order.webp",
    "8b4c5872edb591eb0a8ccd295bd25f7171f0169f9dbfe16c434851b0eb8bcb95":
        "slide-liquid-1-cover.webp",
    "b2f868d9a6aed3e6c8e94be441446f10883bf5cdb2a276de5db1ccb8a2f55d28":
        "slide-liquid-2-benefits.webp",
    "a79b8708e85ff96228fb23d1f07b6621a19e0c7bf5c4c4ca85ee8e344bdf4567":
        "slide-liquid-3-how-to-use.webp",
    "beed1506e93812e3e5a543e17c1972803fc4f94c7ccb0d9555a0d1fec7dd4a99":
        "slide-liquid-4-tank-mates.webp",
    "bb30995e0c38c55b54345db6acc5d94196a781cd86aba712d200df130083bb64":
        "slide-liquid-5-tint-shades.webp",
    "c1fddfa35c13633838c3ba51d65bda336e80414ea651a6aa5fc661cebe6b2474":
        "slide-liquid-6-natural-look.webp",
    "f832e8da0df3be878790a949dddced924c5419bf8bbfd6a5b6fbbde84e3543fe":
        "slide-liquid-7-order.webp",
}

FAVICON = '<link rel="icon" type="image/png" href="favicon.png">'


def main():
    here = Path(__file__).resolve().parent
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "index.html"
    out = here / "site"
    if not source.is_file():
        sys.exit(f"Cannot find {source}")
    if source.resolve() == (out / "index.html").resolve():
        sys.exit("Choose your original index.html, not the one inside 'site'.")

    html = source.read_bytes().decode("utf-8")
    images = {}

    def replace(match):
        data = base64.b64decode(match.group(1))
        digest = hashlib.sha256(data).hexdigest()
        # An image added or changed since this script was made still gets extracted
        name = NAMES.get(digest, f"image-{digest[:10]}.webp")
        images[name] = data
        return name

    html, count = re.subn(r"data:image/webp;base64,([A-Za-z0-9+/=]+)", replace, html)
    if not count:
        sys.exit("No Base64 images found. Is this the original file?")

    if 'href="favicon.png"' not in html:
        newline = "\r\n" if "\r\n" in html else "\n"
        html = html.replace('<meta charset="utf-8">',
                            '<meta charset="utf-8">' + newline + FAVICON, 1)

    out.mkdir(exist_ok=True)
    for name, data in images.items():
        (out / name).write_bytes(data)
    (out / "index.html").write_bytes(html.encode("utf-8"))

    print(f"Replaced {count} Base64 strings with {len(images)} image files.")
    print(f"index.html is now {len(html.encode('utf-8')) / 1024:.0f} KB, in {out}")
    if FAVICON not in html:
        print("Note: favicon line not added; check the <head> by hand.")


if __name__ == "__main__":
    main()
