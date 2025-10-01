#
# This file is the default set of rules to compile a Pebble application.
#
# Feel free to customize this to your needs.
#
import os.path

top = '.'
out = 'build'


def options(ctx):
    ctx.load('pebble_sdk')


def configure(ctx):
    """
    This method is used to configure your build. ctx.load(`pebble_sdk`) automatically configures
    a build for each valid platform in `targetPlatforms`. Platform-specific configuration: add your
    change after calling ctx.load('pebble_sdk') and make sure to set the correct environment first.
    Universal configuration: add your change prior to calling ctx.load('pebble_sdk').
    """
    ctx.load('pebble_sdk')


def build(ctx):
    ctx.load('pebble_sdk')

    build_worker = os.path.exists('worker_src')
    binaries = []

    cached_env = ctx.env
    for platform in ctx.env.TARGET_PLATFORMS:
        ctx.env = ctx.all_envs[platform]
        ctx.set_group(ctx.env.PLATFORM_NAME)
        app_elf = '{}/pebble-app.elf'.format(ctx.env.BUILD_DIR)
        ctx.pbl_build(source=ctx.path.ant_glob('src/c/**/*.c'), target=app_elf, bin_type='app')

        if build_worker:
            worker_elf = '{}/pebble-worker.elf'.format(ctx.env.BUILD_DIR)
            binaries.append({'platform': platform, 'app_elf': app_elf, 'worker_elf': worker_elf})
            ctx.pbl_build(source=ctx.path.ant_glob('worker_src/c/**/*.c'),
                          target=worker_elf,
                          bin_type='worker')
        else:
            binaries.append({'platform': platform, 'app_elf': app_elf})
    ctx.env = cached_env

    ctx.set_group('bundle')    
    ctx.pbl_bundle(binaries=binaries)
     
    def post_build_hook(ctx):
        """Insert the PKTS bundle to the PBW if found."""
        import shutil
        import tempfile
        import zipfile
        
        from waflib import Logs
        
        if os.path.exists('dist/pebble-js-app.js'):
            Logs.pprint("CYAN", "Adding PKTS to PBW")
            js_files = ctx.path.ant_glob('dist/pebble-js-app.*')
            pbw_path = os.path.join(out, ctx.path.name + '.pbw')
            
            with tempfile.TemporaryDirectory() as temp_dir:
                # Extract pbw
                with zipfile.ZipFile(pbw_path, 'r') as pbw:
                    pbw.extractall(temp_dir)

                # Copy JS files
                for js_file in js_files:
                    shutil.copy(js_file.abspath(), os.path.join(temp_dir, js_file.name))

                # Rezip
                with zipfile.ZipFile(pbw_path, 'w', zipfile.ZIP_DEFLATED) as pbw:
                    for root, _, files in os.walk(temp_dir):
                        for file in files:
                            abs_path = os.path.join(root, file)
                            rel_path = os.path.relpath(abs_path, temp_dir)
                            pbw.write(abs_path, rel_path)
    
    ctx.add_post_fun(post_build_hook)




