"""One small program that runs make or render in the installed version."""
import runpy, sys
if __name__ == '__main__':
    sys.argv = sys.argv[1:]; n = sys.argv[0]
    if n not in ('make', 'render'): sys.exit('vm-tool make|render ...')
    runpy.run_module(n, run_name='__main__')
