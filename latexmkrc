# Read automatically by latexmk (editors such as VS Code, TeXstudio, TeXShop,
# and a terminal run of latexmk). You do not need to edit it.
#
# When the PDF goes to an output folder such as build/, LaTeX writes one .aux
# file per \include'd chapter into a matching subfolder (build/chapters/).
# Those folders do not exist on the first compile, so the first run would
# stop with "I can't write on file chapters/....aux". This file creates the
# folders before each LaTeX run, however deeply the chapters are nested
# (hidden folders, symbolic links, build, dist and _local are skipped). It
# also keeps LaTeX from stopping to wait for input after an error.
use File::Path qw(make_path);
use File::Glob qw(bsd_glob);

# A PDF, also when an editor or a terminal runs latexmk without saying so.
$pdf_mode = 1;

# On Windows, use the programs that came with this latexmk, also when another
# LaTeX, such as MiKTeX, comes first on the PATH.
if ($^O eq 'MSWin32' && $0 =~ m{^(.*)[/\\]texmf-dist[/\\]} && -d "$1/bin/windows") {
    (my $own = "$1/bin/windows") =~ tr{/}{\\};
    $ENV{PATH} = "$own;$ENV{PATH}";
}

$pdflatex = 'internal rpi_mirror_dirs pdflatex -interaction=nonstopmode %O %S';
$lualatex = 'internal rpi_mirror_dirs lualatex -interaction=nonstopmode %O %S';

sub rpi_mirror_dirs {
    my $out = $aux_dir ne '' ? $aux_dir : $out_dir;
    if ($out ne '' && $out ne '.') {
        my $walk;
        $walk = sub {
            my ($dir) = @_;
            opendir(my $handle, $dir) or return;
            my @names = grep { !/^\./ } readdir($handle);
            closedir($handle);
            for my $name (@names) {
                my $path = ($dir eq '.') ? $name : "$dir/$name";
                next unless -d $path && !-l $path;
                next if $name eq 'build' || $name eq 'dist' || $name eq '_local';
                make_path("$out/$path") if bsd_glob("$path/*.tex");
                $walk->($path);
            }
        };
        $walk->('.');
    }
    return system(@_);
}
