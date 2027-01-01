from snap import *

if __name__ == "__main__":
    for nm in ["power", "mean", "center"]:
        m = start(nm, filename=nm + "_post", post=True)
        save(nm + "_post_raw", m)
        a = snap(nm + "_post")
        display(a)
